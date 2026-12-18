import subprocess
import sys
import unittest

class PackagingSmokeTests(unittest.TestCase):
    def test_package_imports(self):
        import bazhlang
        self.assertTrue(bazhlang.__version__)

    def test_cli_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "bazhlang.cli", "--help"],
            text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("friendly Bazh", result.stdout)

    def test_cli_version(self):
        result = subprocess.run(
            [sys.executable, "-m", "bazhlang.cli", "--version"],
            text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Bazh", result.stdout)

if __name__ == "__main__":
    unittest.main()
