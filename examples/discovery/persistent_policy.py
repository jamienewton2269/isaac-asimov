"""Reference local policy store. Host must protect database and authorize operators."""
import sqlite3
from contextlib import closing
from connection_policy import Permission

class PersistentPolicy:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))")
            db.execute("INSERT OR IGNORE INTO settings VALUES (1,0)")
            db.execute("CREATE TABLE IF NOT EXISTS grants (peer TEXT, club TEXT, capability TEXT, direction TEXT CHECK(direction IN ('incoming','outgoing')), digest TEXT, PRIMARY KEY(peer,club,capability,direction,digest))")
    def enable(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE settings SET enabled=1 WHERE id=1")
    def approve(self, p):
        if not isinstance(p, Permission) or p.direction not in ("incoming","outgoing"):
            raise ValueError("invalid permission")
        values = (p.peer,p.club,p.capability,p.direction,p.contract_digest)
        if not all(isinstance(v,str) and 0 < len(v) <= 256 and v.strip() for v in values):
            raise ValueError("invalid scope")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR IGNORE INTO grants VALUES (?,?,?,?,?)", values)
    def close(self, peer):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM grants WHERE peer=?", (peer,))
    def disable(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE settings SET enabled=0 WHERE id=1")
            db.execute("DELETE FROM grants")
    def permits(self, p, authenticated_peer, authenticated_club):
        if not isinstance(p, Permission) or p.peer != authenticated_peer or p.club != authenticated_club:
            return False
        try:
            with closing(sqlite3.connect(self.path, timeout=1)) as db:
                return db.execute("SELECT 1 FROM grants JOIN settings ON settings.id=1 AND settings.enabled=1 WHERE peer=? AND club=? AND capability=? AND direction=? AND digest=?", (p.peer,p.club,p.capability,p.direction,p.contract_digest)).fetchone() == (1,)
        except sqlite3.Error:
            return False
