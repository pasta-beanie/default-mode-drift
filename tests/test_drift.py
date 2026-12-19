"""python3 -m unittest discover -s tests    (temporary folders and a stand-in model; nothing real is called)"""
import contextlib
import io
import json
import os
import random
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import drift  # noqa: E402

DREAM = "Could the metronomes be heard locking? Play each beat as a note and time when listeners notice."
HOUR = 3600


class DriftTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        (self.home / "loops").mkdir()
        self.loop("a", "sound")
        self.loop("b", "sound")
        self.loop("c", "neuro")
        self.set()
        self.rest(HOUR)

    def loop(self, name, project, extra=""):
        (self.home / "loops" / f"{name}.md").write_text(f"---\nproject: {project}\n{extra}---\nBody of {name}\n")

    def set(self, reply=DREAM, **cfg):
        code = f"import sys; open({str(self.home / 'asked')!r}, 'a').write(sys.stdin.read()); print({reply!r})"
        (self.home / "config.json").write_text(json.dumps(
            {"enabled": True, "watch": ["work.log"], "command": [sys.executable, "-c", code], **cfg}))

    def rest(self, seconds):
        (self.home / "work.log").touch()
        t = time.time() - seconds
        os.utime(self.home / "work.log", (t, t))

    def cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = drift.main(["--home", str(self.home), *args])
        return code, out.getvalue()

    def why(self):
        return drift.drift(self.home)[1]

    def asked(self):
        return (self.home / "asked").exists()

    def test_at_rest_it_logs_one_daydream(self):
        self.assertEqual(self.cli("tick")[0], 0)
        row, = drift.rows(self.home)
        self.assertEqual((row["text"], row["basis"], row["outcome"]), (DREAM, "speculation", None))

    def test_task_mode_suppresses_it(self):
        self.rest(60)
        self.assertIn("task mode", self.why())
        (self.home / "work.log").unlink()
        self.assertIn("cannot be told", self.why())
        self.assertFalse(self.asked())

    def test_caps(self):
        self.assertIsNone(self.why())
        self.assertIsNone(self.why())
        self.assertIn("this rest", self.why())
        for _ in range(4):
            self.cli("now")
        self.assertIn("today's 6", self.cli("now")[1])

    def test_a_missing_or_broken_config_is_off(self):
        for text in ('{"enabled": false}', '{"enabled": true, "temperature": "hot"}', "{oops", "[]"):
            (self.home / "config.json").write_text(text)
            self.assertIn("switched off", self.why())
        self.assertFalse(self.asked())

    def test_dry_run_calls_nothing_and_writes_nothing(self):
        before = sorted(p.name for p in self.home.rglob("*"))
        self.assertIn("ONE daydream", self.cli("dry-run")[1])
        self.assertEqual(sorted(p.name for p in self.home.rglob("*")), before)

    def test_private_loops_are_never_read(self):
        self.loop("secret", "sound", "private: true\n")
        self.assertEqual(set(drift.loops(self.home)), {"a", "b", "c"})

    def test_temperature(self):
        def seen(t):
            return {drift.choose(self.home, [], t, random.Random(i)) for i in range(60)}
        self.assertEqual(seen(0), {("a", "b")})
        self.assertEqual(seen(0.5), {("a", "b"), ("a", "c"), ("b", "c")})

    def test_new_pairs_and_liked_loops_come_up_more(self):
        def times(data, pair):
            return sum(drift.choose(self.home, data, 1, random.Random(i)) == pair for i in range(300))
        self.assertLess(times([{"loops": ["a", "c"], "outcome": "expired"}], ("a", "c")), 40)
        self.assertGreater(times([{"loops": ["c", "gone"], "outcome": "liked"}], ("a", "c")), 100)

    def test_keep_then_use(self):
        self.cli("now")
        ref = drift.rows(self.home)[0]["id"]
        self.assertEqual(self.cli("used", ref, "built it")[0], 1)
        self.assertEqual(self.cli("+", ref)[0], 0)
        self.assertIn("basis: speculation", (self.home / "kept" / f"{ref}.md").read_text())
        self.assertEqual(self.cli("-", ref)[0], 1)
        self.cli("used", ref, "built it")
        self.assertIn("real work: 1 of 1", self.cli("stats")[1])

    def test_unvoted_daydreams_fade_but_stay_in_the_log(self):
        self.cli("now")
        drift.change(self.home, lambda data: data[0].update(t=time.time() - 25 * HOUR))
        self.assertIn("No live", self.cli()[1])
        self.assertEqual(drift.rows(self.home)[0]["outcome"], "expired")

    def test_a_damaged_log_is_left_alone(self):
        (self.home / "drift.jsonl").write_text("{half\n")
        self.assertEqual(self.cli("tick")[0], 1)
        self.assertEqual((self.home / "drift.jsonl").read_text(), "{half\n")

    def test_replies_are_cut_to_two_sentences_and_empty_ones_refused(self):
        self.assertEqual(drift.tidy("One real link here. Is two a question? Three is too many."), "One real link here. Is two a question?")
        self.set(reply="no")
        self.assertEqual(self.cli("now")[0], 1)
        self.assertEqual(drift.rows(self.home), [])


if __name__ == "__main__":
    unittest.main()
