"""Local SQLite store for calibrations, scale bindings, regions and measurements.

Design:
* Calibrations are immutable rows (JSON). A "binding" says which calibration
  applies to (file SHA-256, page, zone) and records the page geometry it was
  set for. Bindings are append-only; the newest row wins, so the full history
  of scale decisions is kept.
* A binding is valid only if the current page key (SHA-256 + page + geometry)
  equals the stored one; otherwise the scale is INVALID.
* Documents are also indexed by path, so a changed file (new SHA-256 at the
  same path) can be recognised and its old scales shown as INVALID instead of
  silently disappearing or being reused.

Floats are stored via json (repr round-trip), so values come back bit-exact.
No Qt here.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path

from drawingscale.core.calibration import Calibration, Region
from drawingscale.core.model import Measurement, PageKey, utc_now_iso

SCHEMA_VERSION = 1

_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS documents(
    path TEXT NOT NULL, sha256 TEXT NOT NULL, page_count INTEGER,
    first_seen TEXT, last_opened TEXT, PRIMARY KEY(path, sha256));
CREATE TABLE IF NOT EXISTS calibrations(id TEXT PRIMARY KEY, data TEXT NOT NULL, created_at TEXT);
CREATE TABLE IF NOT EXISTS bindings(
    seq INTEGER PRIMARY KEY AUTOINCREMENT, sha256 TEXT NOT NULL, page_index INTEGER NOT NULL,
    zone_id TEXT NOT NULL, page_key TEXT NOT NULL, calibration_id TEXT, created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_bindings ON bindings(sha256, page_index, zone_id, seq);
CREATE TABLE IF NOT EXISTS regions(
    id TEXT PRIMARY KEY, sha256 TEXT NOT NULL, page_index INTEGER NOT NULL,
    page_key TEXT NOT NULL, data TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS measurements(
    id TEXT PRIMARY KEY, sha256 TEXT NOT NULL, page_index INTEGER NOT NULL,
    data TEXT NOT NULL, created_at TEXT, deleted INTEGER NOT NULL DEFAULT 0);
"""


def default_store_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "DrawingScale" / "drawingscale.sqlite3"


@dataclass(frozen=True)
class Binding:
    calibration_id: str | None
    page_key: PageKey
    created_at: str


class Store:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else default_store_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.executescript(_SCHEMA)
        self.db.execute(
            "INSERT OR IGNORE INTO meta(key, value) VALUES('schema_version', ?)", (str(SCHEMA_VERSION),)
        )
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    # ------------------------------------------------------------------ documents
    def remember_document(self, path: str | Path, sha256: str, page_count: int) -> list[str]:
        """Record that ``path`` now has ``sha256``; return OTHER hashes seen at this path."""
        p = str(Path(path).resolve())
        now = utc_now_iso()
        self.db.execute(
            "INSERT INTO documents(path, sha256, page_count, first_seen, last_opened) VALUES(?,?,?,?,?) "
            "ON CONFLICT(path, sha256) DO UPDATE SET last_opened=excluded.last_opened",
            (p, sha256, page_count, now, now),
        )
        self.db.commit()
        rows = self.db.execute(
            "SELECT sha256 FROM documents WHERE path=? AND sha256<>? ORDER BY last_opened DESC", (p, sha256)
        ).fetchall()
        return [r[0] for r in rows]

    # ------------------------------------------------------------------ calibrations
    def save_calibration(self, cal: Calibration) -> None:
        self.db.execute(
            "INSERT OR IGNORE INTO calibrations(id, data, created_at) VALUES(?,?,?)",
            (cal.id, json.dumps(cal.to_dict()), cal.created_at),
        )
        self.db.commit()

    def get_calibration(self, cal_id: str) -> Calibration | None:
        row = self.db.execute("SELECT data FROM calibrations WHERE id=?", (cal_id,)).fetchone()
        return None if row is None else Calibration.from_dict(json.loads(row[0]))

    # ------------------------------------------------------------------ bindings
    def bind(self, key: PageKey, zone_id: str, calibration_id: str | None) -> None:
        self.db.execute(
            "INSERT INTO bindings(sha256, page_index, zone_id, page_key, calibration_id, created_at) "
            "VALUES(?,?,?,?,?,?)",
            (key.doc_sha256, key.page_index, zone_id, json.dumps(key.to_dict()), calibration_id, utc_now_iso()),
        )
        self.db.commit()

    def current_binding(self, sha256: str, page_index: int, zone_id: str) -> Binding | None:
        row = self.db.execute(
            "SELECT calibration_id, page_key, created_at FROM bindings "
            "WHERE sha256=? AND page_index=? AND zone_id=? ORDER BY seq DESC LIMIT 1",
            (sha256, page_index, zone_id),
        ).fetchone()
        if row is None:
            return None
        return Binding(row[0], PageKey.from_dict(json.loads(row[1])), row[2])

    def binding_history(self, sha256: str, page_index: int, zone_id: str) -> list[Binding]:
        rows = self.db.execute(
            "SELECT calibration_id, page_key, created_at FROM bindings "
            "WHERE sha256=? AND page_index=? AND zone_id=? ORDER BY seq",
            (sha256, page_index, zone_id),
        ).fetchall()
        return [Binding(r[0], PageKey.from_dict(json.loads(r[1])), r[2]) for r in rows]

    # ------------------------------------------------------------------ regions
    def add_region(self, key: PageKey, region: Region) -> None:
        self.db.execute(
            "INSERT INTO regions(id, sha256, page_index, page_key, data) VALUES(?,?,?,?,?)",
            (region.id, key.doc_sha256, key.page_index, json.dumps(key.to_dict()), json.dumps(region.to_dict())),
        )
        self.db.commit()

    def delete_region(self, region_id: str) -> None:
        self.db.execute("UPDATE regions SET deleted=1 WHERE id=?", (region_id,))
        self.db.commit()

    def regions(self, sha256: str, page_index: int) -> list[tuple[Region, PageKey]]:
        rows = self.db.execute(
            "SELECT data, page_key FROM regions WHERE sha256=? AND page_index=? AND deleted=0 ORDER BY rowid",
            (sha256, page_index),
        ).fetchall()
        return [(Region.from_dict(json.loads(d)), PageKey.from_dict(json.loads(k))) for d, k in rows]

    # ------------------------------------------------------------------ measurements
    def add_measurement(self, m: Measurement) -> None:
        self.db.execute(
            "INSERT INTO measurements(id, sha256, page_index, data, created_at) VALUES(?,?,?,?,?)",
            (m.id, m.page.doc_sha256, m.page.page_index, json.dumps(m.to_dict()), m.created_at),
        )
        self.db.commit()

    def set_measurement_note(self, mid: str, note: str) -> None:
        """The note is the only editable field (it is not an input of any result)."""
        row = self.db.execute("SELECT data FROM measurements WHERE id=?", (mid,)).fetchone()
        if row is None:
            raise KeyError(mid)
        d = json.loads(row[0])
        d["note"] = note
        self.db.execute("UPDATE measurements SET data=? WHERE id=?", (json.dumps(d), mid))
        self.db.commit()

    def delete_measurement(self, mid: str) -> None:
        self.db.execute("UPDATE measurements SET deleted=1 WHERE id=?", (mid,))
        self.db.commit()

    def measurements(self, sha256: str, page_index: int | None = None) -> list[Measurement]:
        if page_index is None:
            rows = self.db.execute(
                "SELECT data FROM measurements WHERE sha256=? AND deleted=0 ORDER BY rowid", (sha256,)
            ).fetchall()
        else:
            rows = self.db.execute(
                "SELECT data FROM measurements WHERE sha256=? AND page_index=? AND deleted=0 ORDER BY rowid",
                (sha256, page_index),
            ).fetchall()
        return [Measurement.from_dict(json.loads(r[0])) for r in rows]
