import os
import tempfile
import unittest
from pathlib import Path

from dotfilelink.dotfilelink import CreateAction


class GlobSingleTest(unittest.TestCase):
    def test_relative_glob_uses_config_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_dir = Path(tmp) / "config[1]"
            profile = config_dir / "profiles" / "test.default"
            profile.mkdir(parents=True)
            source = config_dir / "user.js"
            source.write_text("test")
            args = {
                "src": "user.js",
                "dest": "profiles/*.default/user.js",
                "dest_type": "glob_single",
            }
            action = CreateAction(args, local_dir=str(config_dir))

            action.execute()

            self.assertEqual(os.readlink(profile / "user.js"), str(source))

    def test_ambiguous_glob_reports_matches_without_creating_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "user.js").touch()
            (root / "a.default").mkdir()
            (root / "b.default").mkdir()
            args = {"src": "user.js", "dest": "*.default/user.js", "dest_type": "glob_single"}
            action = CreateAction(args, local_dir=tmp)

            with self.assertRaises(CreateAction.CreateActionError) as error:
                action.execute()

            self.assertIn("a.default", str(error.exception))
            self.assertIn("b.default", str(error.exception))
            self.assertIn("*.default/user.js", str(error.exception))
            self.assertEqual(list(root.glob("*.default/user.js")), [])
