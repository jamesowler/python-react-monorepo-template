import html
import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

RENDER = Path(__file__).resolve().parents[1] / "scripts" / "render_template.py"


class RenderTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = Path(temp.name) / "app"

    def render(self, *args, name="my-app", success=True):
        result = subprocess.run(
            [sys.executable, RENDER, "--dest", self.app, "--name", name, *args],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def project(self):
        return tomllib.loads((self.app / "backend/pyproject.toml").read_text())

    def test_defaults(self):
        self.render()
        self.assertEqual(self.project()["tool"]["uv"]["build-backend"]["module-name"], "my_app")
        self.assertFalse((self.app / "backend/src/my_app/agents").exists())
        self.assertNotIn("pydantic-ai", str(self.project()["project"]["dependencies"]))
        self.assertNotIn("ANTHROPIC_API_KEY", (self.app / ".env.example").read_text())
        self.assertTrue((self.app / ".github/workflows/ci.yml").is_file())
        self.assertTrue((self.app / ".github/dependabot.yml").is_file())
        for path in self.app.rglob("*"):
            if path.is_file():
                self.assertNotRegex(path.read_text(), r"__[A-Z][A-Z_]+__", str(path))

    def test_overrides_and_agent(self):
        self.render("--package", "custom_api", "--with-pydantic-ai", "--python-version", "3.12")
        self.assertEqual(self.project()["tool"]["uv"]["build-backend"]["module-name"], "custom_api")
        self.assertEqual(self.project()["tool"]["ruff"]["target-version"], "py312")
        self.assertEqual((self.app / "backend/.python-version").read_text().strip(), "3.12")
        self.assertTrue((self.app / "backend/src/custom_api/agents/__init__.py").is_file())
        self.assertIn("pydantic-ai", str(self.project()["project"]["dependencies"]))
        self.assertIn("ANTHROPIC_API_KEY=", (self.app / ".env.example").read_text())

    def test_display_strings_round_trip(self):
        title = 'R&D {Lab} </title> "🎨" __PYTHON_VERSION__'
        description = 'Build "great" {apps} <here> & \\ tools — __CREATED_DATE__'
        self.render("--description", description, "--title", title)
        self.assertEqual(self.project()["project"]["description"], description)
        self.assertEqual(
            json.loads((self.app / "frontend/src/project.json").read_text()),
            {"title": title, "description": description},
        )
        self.assertIn(f"<title>{html.escape(title)}</title>", (self.app / "frontend/index.html").read_text())
        self.assertNotIn(title, (self.app / "frontend/src/App.tsx").read_text())

    def test_invalid_inputs_leave_no_files(self):
        for args in [("--package", "for"), ("--package", "bad-name"), ("--python-version", "3.15.bad")]:
            with self.subTest(args=args):
                self.render(*args, success=False)
                self.assertFalse(self.app.exists())
        self.render(name="class", success=False)
        self.assertFalse(self.app.exists())

    def test_existing_project(self):
        self.render()
        (self.app / ".env").write_text("EXAMPLE=keep")
        self.render(success=False)
        self.render("--force")
        self.assertEqual((self.app / ".env").read_text(), "EXAMPLE=keep")
