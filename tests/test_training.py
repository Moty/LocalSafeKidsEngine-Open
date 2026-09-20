import unittest
import os
import shutil
import tempfile
from localsafekids.training.dataset_generator import SafetyDatasetGenerator


class TestTrainingModule(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_dataset_generation(self):
        results = SafetyDatasetGenerator.export_dataset(self.temp_dir)
        self.assertTrue(os.path.exists(results["train"]))
        self.assertTrue(os.path.exists(results["val"]))
        self.assertGreater(results["total_samples"], 20)

        with open(results["train"], "r", encoding="utf-8") as f:
            first_line = f.readline()
            self.assertIn("messages", first_line)
            self.assertIn("is_safe", first_line)


if __name__ == "__main__":
    unittest.main()
