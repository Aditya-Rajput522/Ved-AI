import os
import sys

from PySide6.QtWidgets import QApplication

from ved_ai.application.session_manager import SessionManager
from ved_ai.infrastructure.diagnostics import configure_diagnostics
from ved_ai.infrastructure.hermes_desktop import HermesDesktopLauncher
from ved_ai.infrastructure.hermes_runtime import HermesRuntime
from ved_ai.infrastructure.memory import MemoryStore
from ved_ai.infrastructure.model_router import ModelRouter
from ved_ai.infrastructure.ollama_runtime import OllamaRuntime
from ved_ai.ui.main_window import MainWindow


def create_session_manager() -> SessionManager:
    return SessionManager(ModelRouter(HermesRuntime(), OllamaRuntime(), memory=MemoryStore()))


def main() -> int:
    configure_diagnostics()
    # Hermes Desktop is the primary UI. Keep the legacy Ved-AI window available only
    # as an explicit diagnostic escape hatch; it is not the normal launch workflow.
    if os.environ.get("VED_AI_LEGACY_UI", "").strip().lower() not in {"1", "true", "yes"}:
        HermesDesktopLauncher().launch()
        return 0
    app = QApplication(sys.argv)
    app.setApplicationName("Ved-AI")
    app.setOrganizationName("Ved-AI")
    window = MainWindow(create_session_manager())
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
