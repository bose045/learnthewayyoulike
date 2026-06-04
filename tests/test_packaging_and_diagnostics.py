import json
import tempfile
import unittest
from pathlib import Path
from urllib.request import urlopen

from ltwyl.app import make_server
from ltwyl.config import AppConfig, default_config
from ltwyl.diagnostics import startup_diagnostics
from ltwyl.resources import resolve_resource_paths


class PackagingAndDiagnosticsTests(unittest.TestCase):
    def test_default_resource_paths_find_web_and_tasks(self):
        paths = resolve_resource_paths()
        self.assertTrue((paths.web_dir / "index.html").is_file())
        self.assertTrue(paths.tasks_dir.exists())

    def test_package_asset_copies_exist_for_installed_runtime(self):
        package_root = Path("ltwyl") / "_assets"
        self.assertTrue((package_root / "web" / "index.html").is_file())
        self.assertTrue(any((package_root / "tasks").rglob("*.json")))

    def test_startup_diagnostics_report_expected_sections(self):
        config = default_config()
        diagnostics = startup_diagnostics(config, task_count=1)
        self.assertTrue(diagnostics["ok"])
        self.assertTrue(diagnostics["web_assets"]["ok"])
        self.assertEqual(diagnostics["tasks"]["loaded_count"], 1)
        self.assertIn("docker", diagnostics)
        self.assertIn("external_datasets", diagnostics)

    def test_health_endpoint_exposes_diagnostics(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            config = AppConfig(
                root_dir=Path.cwd(),
                tasks_dir=Path("tasks"),
                web_dir=Path("web"),
                data_dir=Path(tmp),
                db_path=Path(tmp) / "ltwyl.sqlite3",
                include_authored_tasks=True,
                include_external_datasets=False,
            )
            server = make_server("127.0.0.1", 0, config)
            try:
                host, port = server.server_address
                import threading

                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                with urlopen(f"http://{host}:{port}/api/health", timeout=5) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["status"], "ok")
                self.assertTrue(payload["diagnostics"]["web_assets"]["ok"])
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
