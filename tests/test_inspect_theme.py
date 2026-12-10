import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.inspect_theme import inspect_archive


class InspectArchiveTests(unittest.TestCase):
    def make_archive(self, entries):
        temp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
        temp.close()
        path = Path(temp.name)
        with zipfile.ZipFile(path, "w") as archive:
            for name, content in entries.items():
                archive.writestr(name, content)
        self.addCleanup(path.unlink, missing_ok=True)
        return str(path)

    def make_nested_package(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as package:
            package.writestr("assets/colors.xml", "<resources><color name='accent'>#112233</color></resources>")
            package.writestr("res/drawable-xxhdpi/panel.png", b"placeholder")
        return buffer.getvalue()

    def test_lists_members_and_parses_xml(self):
        path = self.make_archive({
            "themeInfo.xml": "<themeInfo><Summary>Demo theme</Summary></themeInfo>",
            "wallpaper/main.jpg": "not-a-real-image",
            "nested/package.theme": "placeholder",
        })
        result = inspect_archive(path)
        self.assertTrue(result["valid_zip"])
        self.assertEqual(result["member_count"], 3)
        self.assertEqual(result["theme_info"]["metadata"]["Summary"], "Demo theme")
        self.assertIn("nested/package.theme", result["nested_archives"])

    def test_inspects_zip_subpackage_without_extension(self):
        path = self.make_archive({
            "com.android.systemui": self.make_nested_package(),
        })
        result = inspect_archive(path)
        self.assertEqual(len(result["packages"]), 1)
        package = result["packages"][0]
        self.assertEqual(package["path"], "com.android.systemui")
        self.assertIn("assets/colors.xml", package["members"])
        self.assertEqual(package["xml_files"][0]["root_tag"], "resources")

    def test_reports_unsafe_paths(self):
        path = self.make_archive({"../escape.txt": "blocked"})
        result = inspect_archive(path)
        self.assertEqual(result["unsafe_paths"], ["../escape.txt"])

    def test_rejects_windows_style_traversal_and_drive_paths(self):
        path = self.make_archive({
            r"..\escape.txt": "blocked",
            "C:/Windows/system.ini": "blocked",
            "safe/file.txt": "allowed",
        })
        result = inspect_archive(path)
        self.assertCountEqual(
            result["unsafe_paths"],
            [r"..\escape.txt", "C:/Windows/system.ini"],
        )

    def test_invalid_zip_is_reported(self):
        with tempfile.NamedTemporaryFile(suffix=".zip") as temp:
            temp.write(b"not a zip")
            temp.flush()
            result = inspect_archive(temp.name)
        self.assertFalse(result["valid_zip"])
        self.assertTrue(result["errors"])


if __name__ == "__main__":
    unittest.main()
