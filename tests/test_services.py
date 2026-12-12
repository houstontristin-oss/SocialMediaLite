import sqlite3
import tempfile
import unittest
from pathlib import Path

import services as app
from database import connect, initialize, verify_password


class ServicesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "test.db"
        initialize(self.path)
        self.alice = app.register("alice", "alice@example.test", "example-long-password", self.path)
        self.bob = app.register("bob", "bob@example.test", "example-long-password", self.path)

    def test_authentication(self):
        self.assertEqual(app.authenticate("ALICE", "example-long-password", self.path), self.alice)
        self.assertIsNone(app.authenticate("alice", "wrong", self.path))
        with connect(self.path) as conn:
            hashes = [r[0] for r in conn.execute("SELECT password_hash FROM users")]
        self.assertNotEqual(hashes[0], hashes[1])
        self.assertTrue(verify_password("example-long-password", hashes[0]))
        self.assertNotIn("password_hash", app.profile(self.alice, self.path).keys())

    def test_follow_feed_and_unfollow(self):
        app.publish(self.bob, "Hello world", self.path)
        self.assertEqual(len(app.feed(self.alice, self.path)), 0)
        app.follow(self.alice, "bob", self.path)
        app.follow(self.alice, "bob", self.path)
        self.assertEqual(len(app.connections(self.alice, False, self.path)), 1)
        self.assertEqual(app.feed(self.alice, self.path)[0]["body"], "Hello world")
        app.unfollow(self.alice, "bob", self.path)
        self.assertEqual(len(app.feed(self.alice, self.path)), 0)

    def test_constraints(self):
        with self.assertRaises(ValueError):
            app.follow(self.alice, "alice", self.path)
        with self.assertRaises(ValueError):
            app.publish(self.alice, " ", self.path)
        with self.assertRaises(sqlite3.IntegrityError):
            app.register("ALICE", "other@example.test", "example-long-password", self.path)
        with self.assertRaises(sqlite3.IntegrityError):
            app.publish(999, "Orphan", self.path)

if __name__ == "__main__":
    unittest.main()
