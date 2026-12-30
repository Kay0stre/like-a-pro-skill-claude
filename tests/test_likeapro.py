import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import eval_triggers  # noqa: E402

VALID = "---\nname: demo\ndescription: A demo.\n---\n\n# Demo\n"


class CheckTest(unittest.TestCase):
    def test_real_skill_is_valid(self):
        text = (build.SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(build.check(text, "likeapro"), [])

    def test_minimal_skill_is_valid(self):
        self.assertEqual(build.check(VALID, "demo"), [])

    def test_problems_are_reported(self):
        cases = {
            "header": "# Demo\n",
            "invalid name": VALID.replace("demo", "Like A Pro"),
            "does not match": VALID.replace("name: demo", "name: other"),
            "keys not accepted": VALID.replace("name:", "colour: blue\nname:"),
            "too long": VALID.replace("A demo.", "x" * 1025),
            "angle brackets": VALID.replace("A demo.", "A <demo>."),
            "breaks the YAML": VALID.replace("A demo.", "A demo: here."),
            "is empty": VALID.replace("# Demo", ""),
        }
        for expected, text in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, " | ".join(build.check(text, "demo")))


class BuildTest(unittest.TestCase):
    def test_package_holds_the_skill(self):
        with tempfile.TemporaryDirectory() as folder:
            package = build.build(Path(folder, "out", "likeapro.skill"))
            with zipfile.ZipFile(package) as archive:
                self.assertEqual(
                    archive.read("likeapro/SKILL.md"),
                    (build.SKILL / "SKILL.md").read_bytes(),
                )


class PluginTest(unittest.TestCase):
    def test_names_match(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "likeapro")
        self.assertEqual([p["name"] for p in market["plugins"]], ["likeapro"])


class TriggerParserTest(unittest.TestCase):
    def stream(self, skill):
        block = {"type": "tool_use", "name": "Skill", "input": {"skill": skill}}
        return json.dumps({"type": "assistant", "message": {"content": [block]}})

    def test_detects_only_likeapro(self):
        self.assertTrue(eval_triggers.skill_called(self.stream("likeapro")))
        self.assertTrue(eval_triggers.skill_called(self.stream("likeapro:likeapro")))
        self.assertFalse(eval_triggers.skill_called(self.stream("other")))
        self.assertFalse(eval_triggers.skill_called('{"type": "assis'))


class InstallTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name, "folder with spaces")
        self.skill = self.home / "skills/likeapro/SKILL.md"

    def install(self, *args):
        return subprocess.run(
            ["bash", str(ROOT / "install.sh"), *args],
            env={**os.environ, "CLAUDE_CONFIG_DIR": str(self.home)},
            capture_output=True, text=True,
        )

    def test_install_then_uninstall(self):
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(self.skill.read_bytes(), (build.SKILL / "SKILL.md").read_bytes())
        self.assertIn("already up to date", self.install().stdout)
        self.assertEqual(self.install("--uninstall").returncode, 0)
        self.assertFalse(self.skill.parent.exists())
        self.assertIn("not installed", self.install("--uninstall").stdout)

    def test_modified_version_is_kept(self):
        self.install()
        self.skill.write_text("my version", encoding="utf-8")
        self.assertEqual(self.install().returncode, 0)
        saved = list(self.home.glob("backups/likeapro-*/likeapro/SKILL.md"))
        self.assertEqual([p.read_text(encoding="utf-8") for p in saved], ["my version"])
        self.assertNotEqual(self.skill.read_text(encoding="utf-8"), "my version")

    def test_unknown_option_is_refused(self):
        self.assertEqual(self.install("--nope").returncode, 2)
        self.assertFalse(self.home.exists())


if __name__ == "__main__":
    unittest.main()
