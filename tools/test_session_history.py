"""Run the Android history query against the production SQLite schema."""

from pathlib import Path
import re
import sqlite3
import unittest

AGENT = Path(__file__).resolve().parents[1] / "GameLearner/app/src/main/java/app/gamelearner/agent"
SOURCE = (AGENT / "LearningLab.kt").read_text(encoding="utf-8")
SQL = SOURCE.split('const val HISTORY_SQL = """', 1)[1].split('"""', 1)[0]
WINDOW = int(re.search(r"const val WINDOW = (\d+)", (AGENT / "SessionHistory.kt").read_text())[1])


class HistoryQueryTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        for statement in re.findall(r'db\.execSQL\("(CREATE [^"]+)"\)', SOURCE):
            self.db.execute(statement)

    def session(self, game="one", goal="clear", *, learning=1, ended=1, status="stopped"):
        sid = str(self.db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0] + 1)
        self.db.execute(
            "INSERT INTO sessions VALUES(?,?,?,?,?,?,?,?)",
            (sid, game, goal, game, int(sid), ended, status, learning),
        )
        return sid

    def move(self, sid, result, experience=42, *, game="one", goal="clear"):
        self.db.execute(
            "INSERT INTO attempts VALUES(hex(randomblob(16)),?,?,?,0,'model','tap','',1,?,0,?)",
            (sid, game, goal, result, experience),
        )

    def votes(self, game="one", goal="clear"):
        return self.db.execute(SQL, (game, goal, str(WINDOW))).fetchall()

    def test_one_vote_per_experience_and_run(self):
        first = self.session()
        for _ in range(50):
            self.move(first, "progress")
        second = self.session()
        self.move(second, "failure")
        self.move(second, "no_change")
        self.move(second, "progress")
        self.move(second, "no_change", experience=90)
        self.assertEqual(self.votes(), [(42, 2, 1, 1), (90, 2, 0, 1), (42, 1, 1, 0)])

    def test_excludes_unassessed_disabled_and_unfinished(self):
        current = self.session()
        for result in ("pending", "unknown", "interrupted"):
            self.move(current, result)
        self.move(current, "progress", experience=0)
        self.move(self.session(learning=0), "progress")
        self.move(self.session(ended=0), "failure")
        self.move(self.session(status="interrupted"), "progress")
        self.assertEqual(self.votes(), [])

    def test_exact_game_and_goal_on_both_sides(self):
        self.move(self.session(), "progress")
        self.move(self.session(game="two"), "failure", game="two")
        self.move(self.session(goal="score"), "no_change", goal="score")
        self.move(self.session(game="two"), "failure")
        self.move(self.session(), "progress", goal="score")
        self.move("missing", "failure")
        self.assertEqual(self.votes(), [(42, 1, 1, 0)])
        self.assertEqual(self.votes(game="two"), [(42, 2, 0, 1)])
        self.assertEqual(self.votes(goal="score"), [(42, 3, 0, 1)])

    def test_only_completed_learning_runs_with_evidence_consume_the_window(self):
        for _ in range(WINDOW + 3):
            self.move(self.session(), "progress")
        for _ in range(WINDOW + 1):
            self.move(self.session(), "unknown")
            self.move(self.session(learning=0), "failure")
        self.assertEqual([r[1] for r in self.votes()], list(range(WINDOW + 3, 3, -1)))

    def test_clear_is_scoped(self):
        self.move(self.session(), "progress")
        self.move(self.session(game="two"), "failure", game="two")
        for table in re.findall(r'db.delete\("(\w+)", "game=\?", arrayOf\(game\)\)', SOURCE):
            self.db.execute(f"DELETE FROM {table} WHERE game=?", ("one",))
        self.assertEqual(self.votes(), [])
        self.assertEqual(self.votes(game="two"), [(42, 2, 0, 1)])
        for table in ("sessions", "attempts"):
            self.assertEqual(self.db.execute(f"SELECT game FROM {table}").fetchall(), [("two",)])


if __name__ == "__main__":
    unittest.main()
