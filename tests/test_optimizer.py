"""Local fixtures only. No network calls, model requests or real agent dispatch."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import weakref

from PIL import Image, ImageFont

SCRIPT = Path(__file__).resolve().parents[1] / "skills/banks-optimizer/scripts/run.py"
spec = importlib.util.spec_from_file_location("optimizer", SCRIPT)
opt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(opt)


class OptimizerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "approved" / "plan.json"
        self.path.parent.mkdir()
        self.team = opt.make_plan("Import", 4, 24, ["Speed"])
        self.raw = json.dumps(self.team).encode()
        self.path.write_bytes(self.raw)
        self.pin = hashlib.sha256(self.raw).hexdigest()
        self.deadline = time.time() + 300
        self.row = dict(change="Import", measure="Calls", before=9, after=4,
                        state="Proposed", evidence="Synthetic case")
        self.report = dict(task="Example", tag="Local test", results=[self.row],
                           agents={stage: [] for stage in opt.STAGES})

    def admit(self, **kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return opt.admit(self.path, "approved", self.pin, self.deadline, 1, 5, **kw)

    def render(self, folder="report"):
        src = self.root / "results.json"
        src.write_text(json.dumps(self.report), encoding="utf-8")
        out = self.root / folder
        with contextlib.redirect_stdout(io.StringIO()):
            opt.report(src, out)
        return out

    def test_ten_admission_decisions(self):
        old = opt.make_plan("Import", 8, None, opt.PILLARS)
        for plan, issues, critics, passes in [
            (self.team, 1, 1, True), (self.team, 1, 2, False), (self.team, 1, 3, False),
            (old, 1, 2, False), (old, 1, 3, False),
            (dict(self.team, cap=26), 1, 2, False), (dict(self.team, task="Other"), 0, 1, False),
            (dict(agents=4, cap=24), 0, 1, False),
            (opt.make_plan("Import", 4, 24, ["Quality"]), 0, 1, False),
            (self.team, 0, 1, True),
        ]:
            with self.subTest(plan=plan, issues=issues, critics=critics):
                self.path.write_bytes(json.dumps(plan).encode())
                if passes:
                    self.assertEqual(self.admit(issues=issues, critics=critics), self.team)
                else:
                    with self.assertRaises(ValueError):
                        self.admit(issues=issues, critics=critics)

    def test_handoff_uses_only_the_checked_bytes(self):
        real_guard = opt.guard
        for new in [dict(self.team, cap=26), dict(self.team, task="Changed")]:
            self.path.write_bytes(self.raw)

            def swap(*args):
                real_guard(*args)
                tmp = self.root / "replacement"
                tmp.write_text(json.dumps(new), encoding="utf-8")
                tmp.replace(self.path)

            with patch.object(opt, "guard", side_effect=swap):
                self.assertEqual(self.admit(), self.team)
            self.assertEqual(json.loads(self.path.read_bytes()), new)
            with self.assertRaises(ValueError):
                self.admit()

    def test_preview_and_admission_cli(self):
        def cli(*args, plain=False):
            return subprocess.run([sys.executable, "-B", *(["-S"] if plain else []), SCRIPT, *args],
                                  cwd=self.root, text=True, capture_output=True, timeout=15)

        preview = cli("team", "v2", "--task", "Café", "--agents", "128")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        digest = next(s.split()[-1] for s in preview.stdout.splitlines() if s.startswith("Plan SHA256 "))
        budget = ["--deadline", str(self.deadline), "--seconds", "1", "--reserve", "4"]
        args = ["admit", "v2/plan.json", *budget, "--approved-sha256", digest]
        ok = cli(*args, "--revision", "v2", plain=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(json.loads(ok.stdout.splitlines()[-1])["minimum"], 139)
        for rest in [[], ["--revision", "old"]]:
            fail = cli(*args, *rest, plain=True)
            self.assertEqual((fail.returncode, fail.stdout), (2, ""))
        (self.root / "v2/plan.json").write_bytes((self.root / "v2/plan.json").read_bytes() + b"\n")
        self.assertEqual(cli(*args, "--revision", "v2").returncode, 2)
        projected = cli("guard", "v2/plan.json", *budget, plain=True)
        self.assertEqual(projected.returncode, 0)
        self.assertIn("Projection only", projected.stdout)

    def test_even_a_matching_digest_requires_a_full_valid_team(self):
        for raw in [b'{"agents":4,"cap":24}', self.raw.replace(b'"cap":', b'"cap":null,"cap":'),
                    self.raw.replace(b'"first": 1', b'"first": true'),
                    self.raw.replace(b'"last": 4', b'"last": 3'),
                    self.raw.replace(b'"Speed"', b'""')]:
            self.path.write_bytes(raw)
            self.pin = hashlib.sha256(raw).hexdigest()
            with self.assertRaises(ValueError):
                self.admit()

    def test_repeated_fields_in_both_orders(self):
        for raw in ['{"cap":null,"cap":12}', '{"cap":12,"cap":null}', '[{"proof":1,"proof":2}]']:
            with self.assertRaisesRegex(ValueError, "Repeated"):
                json.loads(raw, object_pairs_hook=opt.unique_fields)

    def test_deadline_and_counts(self):
        with patch.object(opt.time, "time", return_value=self.deadline-5):
            with self.assertRaisesRegex(ValueError, "short by 1.00s"):
                self.admit()
        with self.assertRaisesRegex(ValueError, "Need 25"):
            self.admit(issues=1, extra=1)
        with self.assertRaises(ValueError):
            opt.make_plan("Task", 3, None, ["Speed", "Speed "])
        with self.assertRaises(ValueError):
            opt.make_plan("Task", 3, None, ["é", "e\u0301"])

    def test_report_rejects_ambiguous_or_private_fields(self):
        self.report["agents"].update(Research=["é"], Critics=["e\u0301"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.render()
        self.report["agents"].update(Research=["A1"], Critics=["C1"])
        for patch_row in [dict(change=None), dict(measure=False), dict(idMap={})]:
            self.report["results"] = [dict(self.row, **patch_row)]
            with self.assertRaises(ValueError):
                self.render()
        self.report["results"] = [self.row]
        self.report["idMap"] = {}
        with self.assertRaises(ValueError):
            self.render()
        del self.report["idMap"]
        self.assertTrue(self.render().is_dir())

    def test_private_label_and_parent_cleanup(self):
        self.row["change"] = "SENSITIVE " * 100
        with self.assertRaisesRegex(ValueError, "Shorten") as raised:
            self.render()
        self.assertNotIn("SENSITIVE", str(raised.exception))
        self.assertFalse((self.root / "report").exists())
        with self.assertRaises(FileNotFoundError):
            self.render("missing/nested")
        self.assertFalse((self.root / "missing").exists())

    def test_rendered_extremes(self):
        self.assertEqual(opt.bar_offsets([-1e308, 1e308]), [128, 0, 256])
        self.assertEqual(opt.bar_offsets([1.5e308, -1e308]), [102, 256, 0])
        self.assertEqual(opt.bar_offsets([-8, -4]), [256, 0, 128])
        self.row.update(before=-1e308, after=1e308)
        with Image.open(self.render() / "results-1.png") as chart:
            self.assertEqual(chart.size, (1440, 538))

    def test_tiny_value_key_is_page_local(self):
        for i, (a, b, tiny) in enumerate([(1, 1000, True), (-255, 1, True), (0, 1000, False),
                                           (2, 256, True), (3, 256, False), (-1, -2000, True)]):
            self.report["results"] = [dict(self.row, before=a, after=b)] + [self.row] * 6
            self.report["caption"] = "Test"
            out = self.render(str(i))
            for page, y in [(1, 1171), (2, 511)]:
                with Image.open(out / f"results-{page}.png") as im:
                    self.assertEqual(min(im.getpixel((70, y))) > 120, tiny and page == 1)

    def test_previous_page_released(self):
        refs = []
        init = opt.Chart.__init__

        def watch(chart, *args):
            init(chart, *args)
            self.assertTrue(all(r() is None for r in refs))
            refs.append(weakref.ref(chart.img))

        self.report["results"] = [self.row] * 13
        with patch.object(opt.Chart, "__init__", watch):
            self.render()
        self.assertEqual(len(refs), 3)

    def test_unsupported_font_variation_uses_fallback(self):
        main_font = Path("/System/Library/Fonts/SFNS.ttf")
        original = Path.is_file
        opt.typeface.cache_clear()
        self.addCleanup(opt.typeface.cache_clear)
        real_load = ImageFont.truetype

        def loader(path, size):
            if str(path) == str(main_font):
                font = unittest.mock.Mock()
                font.set_variation_by_name.side_effect = ValueError("Unsupported")
                return font
            return real_load(path, size)

        with patch.object(Path, "is_file", lambda p: p == main_font or original(p)), \
                patch.object(ImageFont, "truetype", side_effect=loader):
            self.assertTrue((self.render() / "results-1.png").is_file())


if __name__ == "__main__":
    unittest.main()
