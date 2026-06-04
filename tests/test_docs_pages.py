import unittest
from pathlib import Path


class DocsPagesTests(unittest.TestCase):
    def test_docs_pages_exist_and_are_linked(self):
        web_dir = Path("web")
        index = (web_dir / "index.html").read_text(encoding="utf-8")
        readme = (web_dir / "readme.html").read_text(encoding="utf-8")
        implementation = (web_dir / "implementation.html").read_text(encoding="utf-8")
        references = (web_dir / "references.html").read_text(encoding="utf-8")

        self.assertIn("/readme.html", index)
        self.assertIn("/implementation.html", index)
        self.assertIn("/references.html", index)
        self.assertIn("Why This Exists", readme)
        self.assertIn("1,114 Python problems", readme)
        self.assertIn("Add Your Own Problem Set", readme)
        self.assertIn("/tutor-setup.html", readme)
        self.assertIn("Implementation Notes", implementation)
        self.assertIn("How Difficulty Labels Are Tagged", implementation)
        self.assertIn("How Adaptive Behavior Works Now", implementation)
        self.assertIn("Recommendation Formula", implementation)
        self.assertIn("Future Implementation Roadmap", implementation)
        self.assertIn("hybrid_static_v1", implementation)
        self.assertIn("weighted_mastery_v1", implementation)
        self.assertIn("References And Data Sources", references)
        self.assertIn("Exercism", references)
        self.assertIn("MBPP", references)

    def test_web_files_have_no_mojibake(self):
        for path in Path("web").glob("*.*"):
            if path.suffix not in {".html", ".css", ".js"}:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Â", text, str(path))

    def test_responsive_practice_controls_exist(self):
        index = (Path("web") / "index.html").read_text(encoding="utf-8")
        styles = (Path("web") / "styles.css").read_text(encoding="utf-8")
        app = (Path("web") / "app.js").read_text(encoding="utf-8")

        for expected in [
            'class="mobile-topbar"',
            'data-view="problems"',
            'data-view="code"',
            'data-view="progress"',
            'id="run-summary"',
            'id="progress-status"',
            'id="task-list-status"',
            'id="recommendation-status"',
        ]:
            self.assertIn(expected, index)

        self.assertIn("mobile-view-problems", styles)
        self.assertIn("mobile-view-code", styles)
        self.assertIn("mobile-view-progress", styles)
        self.assertIn("function setMobileView", app)
        self.assertIn("function createTaskButton", app)


if __name__ == "__main__":
    unittest.main()
