"""Smoke tests for the initial repository baseline."""

import unittest

import ved_ai


class ProjectBaselineTests(unittest.TestCase):
    def test_package_version_is_defined(self) -> None:
        self.assertEqual(ved_ai.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
