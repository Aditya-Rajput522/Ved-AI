import threading
import unittest
from unittest.mock import Mock

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout
from ved_ai.infrastructure.fallback_runtime import FallbackRuntime


class FallbackRuntimeTests(unittest.TestCase):
    def test_primary_is_preferred(self):
        primary, fallback = Mock(), Mock()
        primary.respond.return_value = "cloud"
        self.assertEqual(
            FallbackRuntime(primary, fallback).respond("hi", threading.Event()), "cloud"
        )
        fallback.respond.assert_not_called()

    def test_local_fallback_is_used_after_primary_failure(self):
        primary, fallback = Mock(), Mock()
        primary.respond.side_effect = AgentRuntimeError("cloud unavailable")
        fallback.respond.return_value = "local"
        self.assertEqual(
            FallbackRuntime(primary, fallback).respond("hi", threading.Event()), "local"
        )

    def test_timeout_and_cancellation_do_not_switch_runtimes(self):
        for failure in (AgentCancelled(), AgentTimeout("timeout")):
            primary, fallback = Mock(), Mock()
            primary.respond.side_effect = failure
            with self.assertRaises(type(failure)):
                FallbackRuntime(primary, fallback).respond("hi", threading.Event())
            fallback.respond.assert_not_called()

    def test_both_fail_with_safe_combined_error(self):
        primary, fallback = Mock(), Mock()
        primary.respond.side_effect = AgentRuntimeError("secret cloud detail")
        fallback.respond.side_effect = RuntimeError("model missing")
        with self.assertRaisesRegex(AgentRuntimeError, "local fallback failed"):
            FallbackRuntime(primary, fallback).respond("hi", threading.Event())


if __name__ == "__main__":
    unittest.main()
