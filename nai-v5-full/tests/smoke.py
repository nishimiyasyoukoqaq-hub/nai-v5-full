"""Offline maintenance only. Default: full suite. Use --quick for the five core groups."""
import io
import os
import tempfile
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import finish
import lookup


class Check(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="nai-public-check-")
        self.addCleanup(temp.cleanup)
        self.config = Path(temp.name) / "user"
        isolate = patch.dict(os.environ, NAI_V5_CONFIG_DIR=str(self.config))
        isolate.start()
        self.addCleanup(isolate.stop)

    def command(self, tool, args, text=None, rc=0):
        cmd = [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts" / tool), *args]
        result = subprocess.run(cmd, input=text, capture_output=True, encoding="utf-8", timeout=45)
        self.assertEqual(result.returncode, rc, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def profile(self, **data):
        return self.command("finish.py", ["--save-presets", "-"], json.dumps(data))

    def call(self, text, *flags, rc=0, tool="finish.py", spec=False, cli=False):
        args = ["--spec" if spec else "--body", "-"] if tool == "finish.py" else ["batch", "--v5", "-"]
        argv = [str(ROOT / "scripts" / tool), *args, *flags]
        if isinstance(text, dict):
            text = json.dumps(text, ensure_ascii=False)
        if cli:  # Real entry points, including Windows stdin and exit status.
            proc = subprocess.run([sys.executable, "-B", "-X", "utf8", *argv],
                                  input=text, capture_output=True, encoding="utf-8", timeout=45)
            status, out, err = proc.returncode, proc.stdout, proc.stderr
        else:  # Exercise the same parser in-process for parameter combinations.
            stdin = io.TextIOWrapper(io.BytesIO(text.encode()), encoding="utf-8")
            main = finish.main if tool == "finish.py" else lookup.main
            with stdin, patch.object(sys, "argv", argv), patch.object(sys, "stdin", stdin), \
                    redirect_stdout(io.StringIO()) as stdout, redirect_stderr(io.StringIO()) as stderr:
                try:
                    status = main() or 0
                except SystemExit as exc:
                    status = exc.code
                out, err = stdout.getvalue(), stderr.getvalue()
        self.assertEqual(status, rc, err)
        self.assertNotIn("Traceback", err)
        if rc and tool == "finish.py":
            self.assertEqual(out, "")
        return out, err


class Quick(Check):
    def test_solo_and_sizes(self):
        for direction, size in [("方", "1024 × 1024"), ("横", "1216 × 832"), ("竖+2", "768 × 1344")]:
            out, _ = self.call("1girl, solo,", "--no-recap", "--canvas", direction)
            self.assertIn(size, out.splitlines()[-1])
            self.assertIn("【正面】", out)
            self.assertNotIn("【人物串", out)
            self.assertNotIn("【负面】", out)
            self.assertNotIn("质量词", out)
            self.assertNotIn("画师串", out)
            self.assertFalse(self.config.exists())

    def test_duo_and_backlight(self):
        self.profile(uc="lowres, 2::backlighting::,")
        text = "2girls，backlighting，\nCharacter 1: sitting,\nCharacter 2: standing,"
        out, _ = self.call(text, "--no-recap", "--verify-tags", "--character", "girl, black hair,",
                           "--character", "girl, brown hair,", cli=True)
        self.assertLess(out.index("【负面】"), out.index("【人物串 1】"))
        self.assertLess(out.index("black hair"), out.index("【人物串 2】"))
        self.assertIn("brown hair", out.split("【人物串 2】")[1])
        self.assertNotIn("2::backlighting::", out)
        self.assertIn("UC 已移除", out)

        self.assertIn("2girls, backlighting,", out)
        # Both OCs keep their numbers, and a role mismatch stays a diagnostic.
        duo = ["--character", "girl, original, black hair,", "--character", "girl, original, brown hair,"]
        out, err = self.call(text + "\n1.2::Character 2: sitting::,", *duo, "--json-out")
        self.assertIn("动作归属", err)
        self.assertIn("Character 1", json.loads(out)["warnings"][0])
        self.assertNotIn("动作归属", json.loads(out)["base_caption"])

    def test_weights(self):
        self.profile(uc="lowres, 2::backlighting::,")
        for weight, rc in [("1.05", 0), ("1.4", 0), ("1.04", 2), ("1.41", 2)]:
            self.call(f"1girl, smile,\n\n{weight}::smile::,", "--check-only", rc=rc)
        for bad in ("1.2::smile,", "1.2::smile 1.1::. solo,", "1.2::solo::1.1::smile::,"):
            self.call("1girl, " + bad, "--no-recap", "--verify-tags", rc=2)

        old = "1girl, solo,\n1.25::She looks away.::Her hand stays still.\n\n1.2::She looks away.::,1.1::solo::,"
        fixed = "1girl, solo,\n1.25::She looks away::. Her hand stays still.\n\n1.2::She looks away::. 1.1::solo::,"
        out, err = self.call(old, "--strict-tags", "--no-style")
        self.assertIn(fixed, out)
        self.assertIn("REVIEW", err)
        self.assertEqual(out, self.call(fixed, "--strict-tags", "--no-style")[0])
        self.call("1girl, 1.1::She looks away::. zz_bad_after_stop,", "--no-recap", "--strict-tags", rc=1)
        self.call("1girl,\n\n1.2::She looks away::.", rc=2)

        out, _ = self.call("1girl, 1.2::c.c.::, 1.2::persona 5::, 1.1::backlighting::.", "--no-recap", "--strict-tags",
                           "--character", "girl, 1.2::Her coat is blue.::",
                           "--style", "1.1::The paper is rough.::", "--text", "Exact，原字.::")
        self.assertIn("1.2::Her coat is blue::.", out)
        self.assertIn("1.1::The paper is rough::.", out)
        self.assertIn("Text: Exact，原字.::", out)
        self.assertNotIn("2::backlighting::", out.split("【负面】")[1])

        self.assertIn("1.2::c.c.::, 1.2::persona 5::,", out)

    def test_subjects(self):
        chars = ["girl, frostnova_(arknights), white hair,", "boy, doctor (arknights),"]
        text = ("1girl, 1boy,\nCharacter 1: standing,\nCharacter 2: sitting,\n"
                "Character 1 holds Character 2's hand.\n"
                "1.1::Character 1: standing::, 1.1::Character 2: sitting::,")
        out, _ = self.call(text, "--character", chars[0], "--character", chars[1],
                           "--text", "Character 1", "--strict-tags", "--json-out")
        data = json.loads(out)
        self.assertNotIn("Character ", data["base_caption"])
        self.assertIn("frostnova (arknights): standing", data["scene"])
        self.assertIn("doctor (arknights): sitting", data["recap"])
        self.assertIn("doctor (arknights)'s hand", data["base_caption"])
        self.assertEqual(data["text"], ["Character 1"])
        self.assertEqual(data["char_captions"], chars)
        self.call("frostnova (arknights): zz_smoke_unlisted,", "--strict-tags", "--no-recap", rc=1)

        named = "girl, amiya (arknights),"
        oc = "girl, original, brown hair,"
        for a, b, expect1, expect2 in (
            (named, oc, "amiya (arknights)", "Character 2"),
            (oc, named, "Character 1", "amiya (arknights)"),
            (oc, "girl, zz_unknown_oc,", "Character 1", "Character 2"),
            ("girl, original, amiya (arknights),", oc, "Character 1", "Character 2"),
            (named, named, "Character 1", "Character 2"),
            ("girl, amiya (arknights), frostnova (arknights),", "girl, doctor,", "Character 1", "Character 2"),
        ):
            draft = {"body": "2girls,\n人物1: standing,\nCharacter 2: sitting,",
                     "characters": [a, b], "no_recap": True}
            with self.subTest(a=a, b=b):
                out, _ = self.call(draft, spec=True)
                self.assertIn(f"{expect1}: standing,\n{expect2}: sitting,", out)
                self.assertIn("【人物串 2】", out)

    def test_json(self):
        self.profile(style="anime coloring,", uc="lowres,")
        body = "1girl, solo, umbrella, rain,\n1.1::umbrella::,"
        draft = {"body": body, "canvas": "竖", "character": "girl, white hair,"}
        old, _ = self.call(body, "--canvas", "竖", "--character", "girl, white hair,")
        self.assertEqual(old, self.call(draft, spec=True)[0])
        draft["design"] = {"title": "雨夜", "scene": "雨落在伞上。",
                           "layout": [["中景", "伞"]], "palette": [["蓝", "#223344"]]}
        out, _ = self.call(draft, "--json-out", spec=True, cli=True)
        data = json.loads(out)
        self.assertEqual(data["style"], "anime coloring,")
        self.assertEqual(data["char_captions"], [draft["character"]])
        self.assertEqual(data["design"], draft["design"])
        self.assertEqual((data["width"], data["height"]), (832, 1216))
        self.assertIn(data["base_caption"], old)
        self.assertIsNone(data["tag_diagnostics"])

        draft = {"body": "1girl,\n@material silk,\n@detail blue eyes,", "no_recap": True,
                 "density": "detailed", "materials": "on", "lock_uc": True}
        out, _ = self.call(draft, "--density", "simple", "--materials", "off", "--json-out", spec=True)
        self.assertEqual(json.loads(out)["scene"], "1girl,")
        for bad in ({"charaters": []}, {"characters": [1]}, {"no_recap": "false"},
                    {"flags": ["typo"]}, {"lock_uc": "example.txt"}, {"density": "invalid"},
                    {"quality": "best quality", "no_quality": True}):
            with self.subTest(bad=bad):
                self.call({**draft, **bad}, spec=True, rc=2)
        self.call('{"body":"1girl","body":"solo"}', spec=True, rc=2)

        draft = {"body": "1girl, zz_smoke_unlisted,", "no_recap": True,
                 "verify_tags": True, "json_out": True}
        out, _ = self.call(draft, spec=True)
        data = json.loads(out)
        for key in ("warnings", "tag_diagnostics"):
            self.assertTrue(any("MISS zz_smoke_unlisted" in row for row in data[key]))
        self.assertNotIn("MISS", data["base_caption"])
        self.call({**draft, "strict_tags": True}, spec=True, rc=1)


class Extended(Check):
    def test_user_storage(self):
        message = self.profile(quality="best quality,", style="anime coloring,", artist="artist:demo,", uc="lowres,")
        self.assertNotIn("artist:demo", message)
        before = (self.config / "presets.json").read_bytes()
        self.command("finish.py", ["--save-presets", "-"], '{"style":"1.2::rain,"}', rc=2)
        self.assertEqual((self.config / "presets.json").read_bytes(), before)
        self.profile(artist="")
        self.command("finish.py", ["--restore-presets"])
        out, _ = self.call("1girl, solo,", "--no-recap", "--json-out")
        self.assertEqual(json.loads(out)["artist"], "artist:demo,")
        out, _ = self.call("1girl, solo,", "--no-recap", "--json-out", "--no-presets")
        self.assertFalse(any(json.loads(out)[k] for k in ("artist", "style", "quality", "uc")))
        self.assertEqual((self.config / "presets.json").read_bytes(), before)

    def test_personal_samples(self):
        def samples(args, data=None, rc=0):
            return self.command("lookup.py", args, data, rc)
        samples(["find"], rc=1)
        self.assertFalse(self.config.exists())
        row = dict(id="R01", title="轨道", base="rails,", tags=["归途"], curated=True, uc="demo_marker")
        samples(["import-samples", "-"], json.dumps(row))
        samples(["import-samples", "-", "--id", "R02"], "rain,")
        self.assertIn("R01", samples(["find", "归途", "--curated"]))
        self.assertNotIn("demo_marker", samples(["show", "R01"]))
        self.assertIn("demo_marker", samples(["show", "R01", "--with-uc"]))
        saved = self.config / "samples.json"
        prior = saved.read_bytes()
        samples(["import-samples", "-"], json.dumps([dict(id="R03", base="sky,"), row]), rc=2)
        self.assertEqual(saved.read_bytes(), prior)
        samples(["import-samples", "-", "--id", "R01", "--replace"], "snow,")
        self.assertEqual((self.config / "samples.backup.json").read_bytes(), prior)
        self.assertEqual(samples(["show", "R01", "--base-only"]).strip(), "snow,")
        saved.write_text("invalid", encoding="utf8")
        samples(["find", "rain"], rc=2)
        self.call("1girl, solo,", "--strict-tags", "--no-recap")


    def test_batch(self):
        text = "1girl, solo, zz_smoke_unlisted, She sits by the window."
        baseline, _ = self.call(text, "--no-recap")
        out, err = self.call(text, "--no-recap", "--verify-tags")
        self.assertEqual(out, baseline)
        self.assertIn("MISS zz_smoke_unlisted", err)
        self.assertIn("REVIEW", err)
        self.assertIn("WARN", err)
        self.call(text, "--no-recap", "--strict-tags", rc=1)
        self.call(text, "--no-recap", "--verify-tags", "--strict-tags", rc=1)
        self.call(text, tool="lookup.py", rc=1, cli=True)
        out, err = self.call("1girl, sitting by window,", "--no-recap", "--verify-tags", "--check-only")
        self.assertEqual(out, "")
        self.assertIn("MISS sitting by window", err)

        text = "1girl, the legend of zelda, She looks away."
        out, err = self.call(text, "--strict-tags", "--no-recap")
        self.assertIn(text, out)
        self.assertIn("cat=copyright", err)
        self.assertIn("REVIEW", err)

        text = "1girl，solo，low angle，On the left, her hand touches the glass.\nBehind her, a tall tree leans left."
        out, err = self.call(text, "--strict-tags", "--no-recap")
        self.assertIn(text.replace("，", ", "), out)
        self.assertIn("ALIAS", err)
        self.assertIn("REVIEW", err)
        self.assertNotIn("MISS", err)

    def test_index_and_scan_agree(self):
        self.assertTrue(lookup._index_ready())
        keys = {"1girl", "low_angle", "blue_hair", "zz_smoke_no_such_tag"}
        def results():
            rows, aliases = lookup.tags_exact(keys, danbooru=True)
            return sorted(rows), aliases, sorted(lookup.tags_search(["blue", "hair"], danbooru=True))
        with patch.object(lookup, "tags", side_effect=AssertionError("unexpected scan")):
            indexed = results()
        with patch.object(lookup, "_index_ready", return_value=False):
            self.assertEqual(indexed, results())
        self.assertTrue(indexed[0] and indexed[1] and indexed[2])


if __name__ == "__main__":
    if "--quick" in sys.argv and "--full" in sys.argv:
        sys.exit("Choose --quick or --full.")
    quick = "--quick" in sys.argv
    sys.argv = [item for item in sys.argv if item not in ("--quick", "--full")]
    unittest.main(defaultTest="Quick" if quick else None, verbosity=2)
