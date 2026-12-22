"""Offline CLI regression checks. Run from any directory with Python 3.9+."""
import json
import os
import re
import subprocess
import sys
sys.dont_write_bytecode = True
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Smoke(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="NAI isolated ")
        self.addCleanup(temp.cleanup)
        self.config = Path(temp.name)
        self.env = dict(os.environ, NAI_V5_CONFIG_DIR=str(self.config))

    def run_cli(self, tool, args, text=None, rc=0):
        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts" / tool), *args],
            env=self.env, input=text, capture_output=True, encoding="utf-8", timeout=45,
        )
        self.assertEqual(proc.returncode, rc, proc.stderr + proc.stdout)
        self.assertNotIn("Traceback", proc.stderr)
        if rc and tool == "finish.py":
            self.assertEqual(proc.stdout, "")
        return proc.stdout, proc.stderr

    def call(self, text, *flags, rc=0, tool="finish.py"):
        args = ["--body", "-"] if tool == "finish.py" else ["batch", "--v5", "-"]
        return self.run_cli(tool, [*args, *flags], text=text, rc=rc)

    def save_presets(self, payload):
        return self.run_cli("finish.py", ["--save-presets", "-"], text=json.dumps(payload, ensure_ascii=False))

    def uc_block(self, out):
        return out.split("【负面】")[1].split("```")[1]

    def test_clean_empty_and_preset_lifecycle(self):
        self.run_cli("finish.py", ["--clear-presets"])
        status, _ = self.run_cli("finish.py", ["--preset-status"])
        self.assertIn("未完成", status)
        out, err = self.call("1girl, solo,", "--no-recap")
        self.assertIn("NOTE 尚未完成首次预设预填", err)
        self.assertIn("【正面】", out)
        self.assertNotIn("**画师串**", out)
        self.assertNotIn("**质量词**", out)
        self.assertNotIn("【负面】", out)

        # --skip-presets silences first-run reminder while keeping presets empty.
        self.run_cli("finish.py", ["--skip-presets"])
        out, err = self.call("1girl, solo,", "--no-recap")
        self.assertNotIn("NOTE 尚未完成首次预设预填", err)

        # Save user presets including artist string with escaped parens and mixed-line UC.
        self.save_presets({
            "quality": "masterpiece, best quality, ultra complexity,",
            "style": "anime coloring, clean lineart,",
            "artist": r"artist:sample_artist_\(demo\), 0.8::artist:other::,",
            "uc": "lowres, 2::backlighting, worst quality::, blurry,",
        })
        status, _ = self.run_cli("finish.py", ["--preset-status"])
        self.assertIn("已完成", status)
        self.assertIn("已预填", status)

        out, err = self.call("1girl, solo,", "--no-recap", "--strict-tags")
        self.assertNotIn("NOTE 尚未完成首次预设预填", err)
        self.assertIn("**画师串**", out)
        self.assertIn(r"artist:sample_artist_\(demo\)", out)
        self.assertIn("anime coloring, clean lineart,", out)
        self.assertIn("masterpiece, best quality, ultra complexity,", out)
        self.assertIn("2::backlighting, worst quality::", self.uc_block(out))

        # Pasting full rendered reply into lookup.py batch skips saved presets & artist block cleanly.
        bout, berr = self.call(out, "--issues-only", tool="lookup.py")
        self.assertIn("OK general=2", bout)
        self.assertIn("PRESET", berr)
        self.assertNotIn("MISS", bout)

        # Backlit auto-removes backlighting only from user's UC (even in a weighted group).
        out, _ = self.call("1girl, backlighting,", "--no-recap", "--strict-tags")
        self.assertNotIn("backlighting", self.uc_block(out))
        self.assertIn("2::worst quality::", self.uc_block(out))
        self.assertIn("UC 已移除 `backlighting`。", out)

        # --simple-quality removes ultra complexity from user's quality preset.
        out, _ = self.call("1girl, solo,", "--no-recap", "--simple-quality", "--no-artist")
        self.assertNotIn("**画师串**", out)
        self.assertNotIn("ultra complexity", out)
        self.assertIn("masterpiece, best quality,", out)

        # Scene body still forbids artist: tags.
        self.call("1girl, artist:someone,", "--no-recap", rc=2)

    def test_atomic_profile_and_recovery(self):
        self.save_presets({"quality": "best quality,", "style": "lineart,"})
        path = self.config / "presets.json"
        data = path.read_bytes()
        for broken in ({"quality": "new", "style": 234},
                       {"quality": "new", "style": "1.2::lineart,"},
                       {"quality": "new", "uc": "2::blurry"},
                       {"artist": "```"},
                       {"uc": "abc", "uc_default": "def"}):
            self.run_cli("finish.py", ["--save-presets", "-"], json.dumps(broken), rc=2)
            self.assertEqual(path.read_bytes(), data)
        self.run_cli("finish.py", ["--clear-presets", "--body", "-"], "solo,", rc=2)
        self.assertEqual(path.read_bytes(), data)
        self.run_cli("finish.py", ["--clear-presets"])
        self.run_cli("finish.py", ["--clear-presets"])
        self.assertEqual((self.config / "presets.backup.json").read_bytes(), data)
        self.run_cli("finish.py", ["--restore-presets"])
        self.assertEqual(path.read_bytes(), data)

    def test_replace_failure_preserves_current_profile(self):
        import importlib.util
        from unittest.mock import patch
        self.save_presets({"style": "lineart,"})
        path = self.config / "presets.json"
        before = path.read_bytes()
        spec = importlib.util.spec_from_file_location("isolated_profile", ROOT / "scripts" / "presets.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        replace = os.replace

        def fail_current(src, dst):
            if Path(dst) == path:
                raise OSError("simulated interrupted save")
            return replace(src, dst)

        with patch.dict(os.environ, NAI_V5_CONFIG_DIR=str(self.config)), patch.object(os, "replace", fail_current):
            with self.assertRaises(OSError):
                module.update("save", lambda data: None, {"style": "painting,"})
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(list(self.config.glob(".nai-*")))

    def test_read_only_and_legacy_import(self):
        old = self.config / "old assets"
        old.mkdir()
        (old / "style.txt").write_text("lineart,", encoding="utf-8")
        (old / "quality.txt").write_text("", encoding="utf-8")
        self.save_presets({"quality": "best quality,"})
        self.run_cli("finish.py", ["--import-legacy", str(old)])
        out, _ = self.call("1girl,", "--no-recap")
        self.assertIn("best quality,", out)
        self.assertIn("lineart,", out)
        path = self.config / "presets.json"
        path.write_bytes(b"invalid input must not be read")
        out, _ = self.call("1girl,", "--no-recap", "--no-presets", "--strict-tags",
                           "--style", "anime coloring,", "--uc", "lowres,")
        self.assertNotIn("lineart,", out)
        self.assertIn("lowres,", out)
        self.assertEqual(path.read_bytes(), b"invalid input must not be read")
        self.run_cli("finish.py", ["--save-presets", "-"], '{"quality":"new"}', rc=2)
        self.run_cli("finish.py", ["--restore-presets"])
        self.assertIn("best quality", path.read_text(encoding="utf-8"))

    def test_presets_cannot_cut_tags_or_hide_misses(self):
        self.save_presets({"artist": "red", "style": "lineart,", "uc": "text,", "quality": "hair,"})
        body = "1girl, red hair, english text, title, solo,"
        out, err = self.call(body, "--no-recap", "--strict-tags")
        self.assertIn(body, out)
        self.assertNotIn("MISS", err)
        report, _ = self.call(body, tool="lookup.py")
        self.assertIn("red_hair", report)
        self.assertIn("english_text", report)
        self.save_presets({"style": "unlisted_demo_tag,"})
        self.call("1girl, unlisted_demo_tag,", "--no-recap", "--strict-tags", rc=1)

    def test_numeric_symbols_long_names_and_separators(self):
        text = "1girl, 1.2::2023::, 1.2::persona 5::, 1.1::solo:: 1.1::smile::,"
        out, err = self.call(text, "--no-recap", "--strict-tags")
        self.assertIn(text, out)
        self.assertNotIn("MISS", err)
        self.call("1girl, 1.2::42::.", "--no-recap", "--verify-tags")
        self.call("1girl, 1.2::tokyo magnitude 8.0::,", "--no-recap", "--strict-tags")
        prose, _ = self.call("1girl, 1.2::Her score is 9.5.::", "--no-recap", "--strict-tags")
        self.assertIn("9.5 ::.", prose)
        self.call("1girl, 1.2::smile 1.1::. solo,", "--no-recap", rc=2)
        title = "ano hi mita hana no namae wo bokutachi wa mada shiranai."
        result, _ = self.call("1.2::" + title + "::,", tool="lookup.py")
        self.assertIn("cat=copyright", result)
        self.call("1girl, ...,\n\n1.2::...::,", "--strict-tags")
        self.call("1girl, ._.,\n\n1.2::._.::,", "--strict-tags")
        self.call("1girl, ink,\n\n1.2::ink.::,", rc=2)

    def test_weighted_quality_and_uc_preservation(self):
        raw = "lowres,  blurry,\n\nbad anatomy"
        self.save_presets({"quality": "1.4::masterpiece, best quality::, ultra complexity,",
                           "uc": raw})
        out, _ = self.call("1girl, backlighting,", "--simple-quality", "--no-recap")
        self.assertIn("1.4::masterpiece, best quality::,", out)
        self.assertNotIn("ultra complexity", out)
        self.assertIn(raw, self.uc_block(out))
        self.assertNotIn("UC 已", out)
        line = "1.2::She leans forward::. 1.2::She holds still::."
        out, _ = self.call("1girl, backlighting,", "--uc", "2::backlighting::, " + line, "--no-recap")
        self.assertIn(line, self.uc_block(out))
        self.assertNotIn("::.,", out)
        out, _ = self.call("1girl,", "--uc", "lowres，blurry，", "--no-recap")
        self.assertIn("lowres, blurry,", self.uc_block(out))

    def test_solo_and_sizes(self):
        for direction, size in [("方", "1024 × 1024"), ("横", "1216 × 832"), ("竖+2", "768 × 1344")]:
            out, _ = self.call("1girl, solo,", "--no-recap", "--canvas", direction)
            self.assertIn(size, out.splitlines()[-1])
            self.assertIn("【正面】", out)
            self.assertNotIn("【人物串", out)

    def test_duo_and_backlight(self):
        self.save_presets({"uc": "lowres, 2::backlighting::, worst quality,"})
        text = "2girls, backlighting,\nCharacter 1: sitting,\nCharacter 2: standing,"
        out, _ = self.call(text, "--no-recap", "--verify-tags", "--character", "girl, black hair,",
                           "--character", "girl, brown hair,")
        self.assertLess(out.index("【负面】"), out.index("【人物串 1】"))
        self.assertLess(out.index("black hair"), out.index("【人物串 2】"))
        self.assertIn("brown hair", out.split("【人物串 2】")[1])
        self.assertNotIn("backlighting", self.uc_block(out))
        self.assertIn("UC 已移除 `backlighting`。", out)

    def test_weights_and_number_endings(self):
        for weight, rc in [("1.05", 0), ("1.4", 0), ("1.04", 2), ("1.41", 2)]:
            self.call(f"1girl, smile,\n\n{weight}::smile::,", "--check-only", rc=rc)
        # Valid digit-ending weighted tags & sentences must pass.
        for valid in (
            "1girl, 1.2::year 2026::,",
            "1girl, 1.2::persona 5::,",
            "1girl, 1.2::splatoon 3::",
            "1girl, 1.2::xenoblade chronicles 2::, 1.1::smile::,",
            "1girl,\n1.2::She counts to 3.::",
            "1girl,\n1.2::She counts to 3 ::. 1.1::solo::,",
            "1girl, 1.2::42::.",
        ):
            out, _ = self.call(valid, "--no-recap", "--no-style")
            if "3 ::." in valid:
                self.assertIn("1.2::She counts to 3 ::.", out)
        # Genuine unclosed or adjacent-unseparated weights must fail.
        for invalid in (
            "1girl, 1.2::smile,",
            "1girl, 1.2::smile, 1.1::eyes::,",
            "1girl, 1.2::smile, 1.1:: eyes::,",
            "1girl, 1.2::solo::1.1::smile::,",
        ):
            self.call(invalid, "--no-recap", rc=2)
        self.call("1girl, 1.2::solo::1.1::smile::,", tool="lookup.py", rc=2)

    def test_dot_ending_official_tags_preserved(self):
        # Official dot-ending tags (weighted, grouped, or unweighted) must never be mutated or dropped.
        draft = (
            "1girl, 1.2::c.c.::, 1.1::kimi no na wa.::, 1.1::...::, 1.1::._.::, "
            "1.1::1girl, c.c.::, 1.1::ink.::, 1.1::mirin.::, super smash bros.,"
        )
        out, err = self.call(draft, "--no-recap", "--no-style", "--strict-tags")
        for kept in ("1.2::c.c.::,", "1.1::kimi no na wa.::,", "1.1::...::,", "1.1::._.::,", "1.1::ink.::,", "1.1::mirin.::,"):
            self.assertIn(kept, out)
        # ink. must stay artist tag, not silently mutate into general tag 'ink'.
        self.assertIn("cat=artist", err)
        self.assertIn("cat=copyright", err)
        self.assertIn("cat=character", err)
        self.assertNotIn("MISS", err)

    def test_sentence_stops_and_spacing(self):
        old = "1girl, solo,\n1.25::She looks away.::Her hand stays still.\n\n1.2::She looks away.::,1.1::solo::,"
        fixed = "1girl, solo,\n1.25::She looks away::. Her hand stays still.\n\n1.2::She looks away::. 1.1::solo::,"
        out, err = self.call(old, "--strict-tags", "--no-style")
        self.assertIn(fixed, out)
        self.assertIn("REVIEW", err)
        self.assertEqual(out, self.call(fixed, "--strict-tags", "--no-style")[0])
        self.call("1girl, 1.1::She looks away::. zz_bad_after_stop,", "--no-recap", "--strict-tags", rc=1)
        self.call("1girl,\n\n1.2::She looks away::.", rc=2)

    def test_literal_and_weighted_fields(self):
        self.save_presets({"uc": "lowres, 2::backlighting::,"})
        out, _ = self.call("1girl, 1.1::backlighting::.", "--no-recap", "--strict-tags",
                           "--character", "girl, 1.2::Her coat is blue.::",
                           "--style", "1.1::The paper is rough.::", "--text", "Exact，原字.::")
        self.assertIn("1.2::Her coat is blue::.", out)
        self.assertIn("1.1::The paper is rough::.", out)
        self.assertIn("Text: Exact，原字.::", out)
        self.assertNotIn("backlighting", self.uc_block(out))

    def test_prose_with_commas_and_mixed_lines(self):
        prose_cases = [
            "Small in the lower right, below the skyline.",
            "From the doorway, a beam reaches her hand.",
            "Behind her, a tall tree leans left.",
            "Near the door, she pauses.",
            "At dusk, shadows lengthen across the floor.",
            "Between them, a white cord hangs loose.",
            "1.2::Her coat shifts, catching the light.::",
            "Outside, rain taps the glass.",
        ]
        for line in prose_cases:
            out, err = self.call(f"1girl,\n{line}", "--no-recap", "--no-style", "--strict-tags")
            self.assertIn("REVIEW", err, line)
            self.assertNotIn("MISS", err, line)

        # Mixed line with typo still catches the typo.
        text = "1girl, solo, zz_smoke_unlisted, She sits by the window."
        baseline, _ = self.call(text, "--no-recap")
        out, err = self.call(text, "--no-recap", "--verify-tags")
        self.assertEqual(out, baseline)
        self.assertIn("MISS zz_smoke_unlisted", err)
        self.assertIn("REVIEW", err)
        self.assertIn("WARN", err)
        self.call(text, "--no-recap", "--strict-tags", rc=1)
        self.call(text, tool="lookup.py", rc=1)

    def test_fullwidth_comma_escapes_optional_lines_and_lint(self):
        # Full-width commas normalized in body, preserved in --lock-uc and --text.
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as f:
            f.write("lowres，blurry，")
            lock_path = Path(f.name)
        try:
            out, err = self.call(
                "1girl，solo，low angle，On the left, her hand touches the glass.",
                "--strict-tags", "--no-recap", "--lock-uc", str(lock_path), "--text", "你好，世界",
            )
            self.assertIn("1girl, solo, low angle, On the left, her hand touches the glass.", out)
            self.assertIn("lowres，blurry，", out)
            self.assertIn("Text: 你好，世界", out)
            self.assertIn("ALIAS", err)
            self.assertIn("REVIEW", err)
        finally:
            lock_path.unlink(missing_ok=True)

        # Escaped parens rejected in body.
        self.call(r"1girl, watercolor \(medium\),", "--no-recap", rc=2)

        # Case-insensitive @Material and no excess blank lines after stripping.
        out, _ = self.call("1girl, lamp,\n\n@Material Brass rim.\n\nsunlight,", "--no-recap", "--materials", "off")
        self.assertNotIn("@Material", out)
        self.assertNotIn("\n\n\n", out)

        # --lint counts scene paragraphs separately from recap.
        _, err = self.call("1girl, solo,\n\nwindow, sunlight,\n\n1.2::window::,", "--lint", "--check-only")
        self.assertIn("正文 2 块，复述 1 项", err)

    def test_comic_example_without_any_presets(self):
        page, _ = self.run_cli("lookup.py", ["guide", "comics#example"])
        base, *panels = re.findall(r"```text\n(.*?)\n```", page, re.S)
        self.assertEqual(len(panels), 4)
        flags = [value for slot in panels for value in ("--character", slot)]
        out, _ = self.call(base, "--strict-tags", "--no-presets", *flags)
        self.assertEqual(out.count("【人物串 "), 4)
        self.assertEqual(re.findall(r"```text\n(.*?)\n```", out, re.S), [base, *panels])
        self.assertNotIn("【负面】", out)
        self.assertNotIn("画内文字", out)
        self.assertFalse((self.config / "presets.json").exists())

    def test_comic_uc_is_per_request(self):
        self.save_presets({"uc": "frame, multiple views, lowres,"})
        page, _ = self.call("1girl, solo, comic, 4koma,", "--no-recap", "--strict-tags",
                            "--allow", "frame", "--allow", "multiple views")
        self.assertIn("lowres", page)
        self.assertNotIn("multiple views", page.split("UC 已移除")[0])
        single, _ = self.call("1girl, solo,", "--no-recap")
        self.assertIn("frame, multiple views, lowres,", single)

    def test_action_and_optics_guides(self):
        part, _ = self.run_cli("lookup.py", ["guide", "action#pair"])
        block, = re.findall(r"```text\n(.*?)\n```", part, re.S)
        out, _ = self.call("2girls, bridge, railing,\n" + block, "--strict-tags", "--no-recap",
                           "--character", "girl, black hair,", "--character", "girl, white hair,")
        self.assertIn(block, out)
        self.assertEqual(out.count("【人物串 "), 2)
        out, _ = self.call("rain, window, water drop,\nThe drops cling to the outer pane.",
                           "--strict-tags", "--no-recap", "--materials", "off")
        self.assertIn("The drops cling to the outer pane.", out)

    def test_title_before_prose_and_zh_backfill(self):
        text = "1girl, the legend of zelda, She looks away."
        out, err = self.call(text, "--strict-tags", "--no-recap")
        self.assertIn(text, out)
        self.assertIn("cat=copyright", err)
        self.assertIn("REVIEW", err)

        # zh backfills original tags.tsv.gz and demotes artist mismatch 'grain' below 'film_grain'.
        out, _ = self.run_cli("lookup.py", ["zh", "--v5", "颗粒"])
        lines = [l for l in out.splitlines() if l.strip()]
        self.assertTrue(lines[0].startswith("film_grain"), out)
        self.assertTrue(any("grain  cat=artist" in l for l in lines), out)

        out, _ = self.run_cli("lookup.py", ["zh", "--v5", "表情合集"])
        self.assertIn("expressions  cat=general", out)

        # --launcher still works with bundled Launcher cache.
        out, _ = self.run_cli("lookup.py", ["exact", "--launcher", "overlighting", "bird's eye view"])
        self.assertIn("launcher:autocomplete", out)

        # Invalid guide topic returns clean CLI error (no Traceback).
        self.run_cli("lookup.py", ["guide", "nonexistent_topic"], rc=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
