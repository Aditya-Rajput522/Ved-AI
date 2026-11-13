"""Explicit live smoke through the production composition and existing UI slot."""

import argparse
import json
import os
import sys
from unittest.mock import patch

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication

from ved_ai.main import create_session_manager
from ved_ai.ui.main_window import MainWindow


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--browser-live", action="store_true")
    args = parser.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication([])
    sessions = create_session_manager()
    sessions.runtime.initialize()
    print("Production Harness adapter initialization: PASS", flush=True)
    if not (args.live or args.browser_live):
        return 0
    window = MainWindow(sessions)
    if args.browser_live:
        window.approve.click()
    replies, failures = [], []
    loop = QEventLoop()
    sessions.assistant_message.connect(lambda reply: (replies.append(reply), loop.quit()))
    sessions.error_occurred.connect(lambda error: (failures.append(error), loop.quit()))
    timer = QTimer()
    timer.setSingleShot(True)
    timer.timeout.connect(lambda: (failures.append("UI smoke timed out"), loop.quit()))
    timer.start(125000)
    with patch("ved_ai.ui.main_window.QMessageBox.warning"):
        prompt = (
            "Use the browser tools to navigate to https://example.com. Inspect the page, "
            "then return the exact current URL, page title, and main heading. Do not answer "
            "from prior knowledge."
            if args.browser_live
            else "Say hello in one short sentence. Do not use any tools."
        )
        window.input.setText(prompt)
        window.send.click()
        loop.exec()
        timer.stop()
        stopped = sessions.shutdown()
        app.processEvents()
        transcript = window.transcript.toPlainText()
        status = window.status.text()
        window.close()
    success = (
        bool(replies)
        and not failures
        and stopped
        and replies[-1] in transcript
        and status == "Status: Completed"
    )
    if args.browser_live:
        success = success and "Example Domain" in replies[-1] and "example.com" in replies[-1]
    print(
        json.dumps(
            {
                "success": success,
                "response": replies[-1] if replies else None,
                "errors": failures,
                "ui_status": status,
                "response_in_ui": bool(replies and replies[-1] in transcript),
                "browser_mode": args.browser_live,
            },
            ensure_ascii=False,
        )
    )
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
