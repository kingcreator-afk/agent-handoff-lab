"""Run with Python 3.9+. All data is fictional and local."""
import sqlite3
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path


def open_queue(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS queue (
        task TEXT PRIMARY KEY, version INTEGER, asset TEXT, approved INTEGER
    )""")
    return db


def propose(db, task, asset, expected):
    """Reject stale edits and invalidate approval on every revision."""
    with db:
        if expected == 0:
            db.execute("INSERT INTO queue VALUES (?, 1, ?, 0)", (task, asset))
        else:
            result = db.execute(
                "UPDATE queue SET asset=?, version=version+1, approved=0 "
                "WHERE task=? AND version=?", (asset, task, expected))
            if not result.rowcount:
                raise ValueError("Stale or missing revision")


def approve(db, task, version):
    """Simulated human decision. Authentication belongs outside this demo."""
    with db:
        result = db.execute(
            "UPDATE queue SET approved=1 WHERE task=? AND version=?",
            (task, version))
        if not result.rowcount:
            raise ValueError("Stale or missing revision")


def handoff(db, task):
    return db.execute(
        "SELECT version, asset FROM queue WHERE task=? AND approved=1",
        (task,)).fetchone()


class HandoffTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "tasks.db"
        self.db = open_queue(self.path)
        self.addCleanup(self.db.close)
        propose(self.db, "hoodie", "gold-v1", 0)

    def test_draft_is_hidden(self):
        self.assertIsNone(handoff(self.db, "hoodie"))

    def test_new_session_reads_approved_asset(self):
        approve(self.db, "hoodie", 1)
        self.db.close()
        fresh = open_queue(self.path)
        self.addCleanup(fresh.close)
        self.assertEqual(handoff(fresh, "hoodie"), (1, "gold-v1"))

    def test_edit_requires_new_approval(self):
        approve(self.db, "hoodie", 1)
        propose(self.db, "hoodie", "red-v2", 1)
        self.assertIsNone(handoff(self.db, "hoodie"))
        approve(self.db, "hoodie", 2)
        self.assertEqual(handoff(self.db, "hoodie"), (2, "red-v2"))

    def test_late_approval_fails(self):
        propose(self.db, "hoodie", "red-v2", 1)
        with self.assertRaises(ValueError):
            approve(self.db, "hoodie", 1)
        self.assertIsNone(handoff(self.db, "hoodie"))

    def test_stale_worker_cannot_overwrite(self):
        propose(self.db, "hoodie", "red-v2", 1)
        approve(self.db, "hoodie", 2)
        with self.assertRaises(ValueError):
            propose(self.db, "hoodie", "late-edit", 1)
        self.assertEqual(handoff(self.db, "hoodie"), (2, "red-v2"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
