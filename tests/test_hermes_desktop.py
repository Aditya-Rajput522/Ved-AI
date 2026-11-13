import unittest
from pathlib import Path
from unittest.mock import patch

from ved_ai.domain.agent_runtime import AgentRuntimeError
from ved_ai.infrastructure.hermes_desktop import HermesDesktopLauncher


class HermesDesktopLauncherTests(unittest.TestCase):
    def test_command_uses_official_launcher_and_shared_home(self):
        launcher = HermesDesktopLauncher(Path("C:/hermes"), Path("C:/data"), Path("C:/workspace"))
        with patch.object(Path, "is_file", return_value=True):
            command = launcher.command()
        self.assertEqual(command[1:3], ["desktop", "--hermes-root"])
        self.assertIn(str(Path("C:/workspace")), command)

    def test_missing_official_app_fails_closed(self):
        launcher = HermesDesktopLauncher(Path("C:/hermes"), Path("C:/data"), Path("C:/workspace"))
        with patch.object(Path, "is_file", return_value=False):
            with self.assertRaisesRegex(AgentRuntimeError, "Official Hermes Desktop"):
                launcher.command()

    def test_launch_passes_shared_home_without_replacing_legacy_sources(self):
        launcher = HermesDesktopLauncher(Path("C:/hermes"), Path("C:/data"), Path("C:/workspace"))
        with (
            patch.object(launcher, "command", return_value=["hermes.exe", "desktop"]),
            patch("ved_ai.infrastructure.hermes_desktop.subprocess.Popen") as popen,
        ):
            launcher.launch()
        self.assertEqual(popen.call_args.kwargs["env"]["HERMES_HOME"], str(Path("C:/data")))


if __name__ == "__main__":
    unittest.main()
