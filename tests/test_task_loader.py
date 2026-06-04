import unittest
from pathlib import Path

from ltwyl.task_loader import load_tasks


class TaskLoaderTests(unittest.TestCase):
    def test_load_sample_tasks(self):
        tasks = load_tasks(Path("tasks"))

        self.assertIn("python.easy.hello_function", tasks)
        self.assertIn("cpp.easy.clamp_value", tasks)
        self.assertEqual(tasks["python.easy.hello_function"].language, "python")
        self.assertEqual(tasks["cpp.easy.clamp_value"].language, "cpp")


if __name__ == "__main__":
    unittest.main()
