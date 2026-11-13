import logging
import unittest

from ved_ai.infrastructure.diagnostics import RedactingFilter


class RedactingFilterTests(unittest.TestCase):
    def test_secrets_are_redacted_after_message_interpolation(self):
        record = logging.LogRecord(
            "test",
            logging.INFO,
            __file__,
            0,
            "token=%s; password: dummy-password, API_KEY = dummy-key secret=dummy-secret",
            ("dummy-token",),
            None,
        )

        self.assertTrue(RedactingFilter().filter(record))
        self.assertEqual(
            record.getMessage(),
            "token=[REDACTED]; password=[REDACTED], API_KEY=[REDACTED] secret=[REDACTED]",
        )
        self.assertEqual(record.args, ())

    def test_ordinary_message_is_preserved(self):
        record = logging.LogRecord(
            "test",
            logging.INFO,
            __file__,
            0,
            "Task %s completed",
            ("demo",),
            None,
        )

        RedactingFilter().filter(record)

        self.assertEqual(record.getMessage(), "Task demo completed")


if __name__ == "__main__":
    unittest.main()
