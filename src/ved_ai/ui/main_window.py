import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ved_ai.application.session_manager import SessionManager

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, sessions: SessionManager):
        super().__init__()
        self.sessions = sessions
        self.setWindowTitle("Ved-AI — Personal Computer Operator")
        self.resize(1050, 700)
        self._build()
        self._wire()

    def _build(self):
        central = QWidget()
        root = QVBoxLayout(central)
        header = QHBoxLayout()
        brand = QLabel("VED-AI")
        brand.setStyleSheet("font-size: 22px; font-weight: 700;")
        self.status = QLabel("Status: Idle")
        self.status.setAlignment(Qt.AlignmentFlag.AlignRight)
        header.addWidget(brand)
        header.addStretch(1)
        header.addWidget(self.status)
        root.addLayout(header)

        split = QSplitter(Qt.Orientation.Horizontal)
        chat = QWidget()
        chat_layout = QVBoxLayout(chat)
        chat_layout.addWidget(QLabel("Conversation"))
        self.transcript = QTextEdit()
        self.transcript.setReadOnly(True)
        chat_layout.addWidget(self.transcript, 1)
        compose = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Tell Ved-AI what you want to do…")
        self.send = QPushButton("Send")
        compose.addWidget(self.input, 1)
        compose.addWidget(self.send)
        chat_layout.addLayout(compose)

        side = QWidget()
        side_layout = QVBoxLayout(side)
        side_layout.addWidget(QLabel("Task controls"))
        self.pause = QPushButton("Pause")
        self.resume = QPushButton("Resume")
        self.stop = QPushButton("Stop")
        for button in (self.pause, self.resume, self.stop):
            side_layout.addWidget(button)
        side_layout.addSpacing(16)
        side_layout.addWidget(QLabel("Approval panel"))
        side_layout.addWidget(QLabel("Cloud browser tools - next task only"))
        self.approve = QPushButton("Approve next browser task")
        side_layout.addWidget(self.approve)
        side_layout.addStretch(1)
        split.addWidget(chat)
        split.addWidget(side)
        split.setSizes([760, 260])
        root.addWidget(split, 1)
        self.setCentralWidget(central)
        self.pause.setEnabled(False)
        self.resume.setEnabled(False)
        self.stop.setEnabled(False)

    def _wire(self):
        self.send.clicked.connect(self._send)
        self.input.returnPressed.connect(self._send)
        self.pause.clicked.connect(self.sessions.pause_task)
        self.resume.clicked.connect(self.sessions.resume_task)
        self.stop.clicked.connect(self.sessions.stop_task)
        self.approve.clicked.connect(self.sessions.approve_demo_request)
        self.sessions.status_changed.connect(self._status_changed)
        self.sessions.progress.connect(self._progress)
        self.sessions.assistant_message.connect(self._assistant_message)
        self.sessions.error_occurred.connect(self._error)

    def _send(self):
        message = self.input.text().strip()
        if not message or not self.send.isEnabled():
            return
        if self.sessions.submit_instruction(message):
            self.transcript.append(f"<b>You:</b> {self._escape(message)}")
            self.input.clear()
            self.send.setEnabled(False)
            self.stop.setEnabled(True)

    def _status_changed(self, status):
        self.status.setText(f"Status: {self._escape(status)}")
        active = status in ("Running", "Paused")
        self.send.setEnabled(not active)
        # The recovered Ollama runner cannot pause or resume in-flight inference.
        self.pause.setEnabled(False)
        self.resume.setEnabled(False)
        self.stop.setEnabled(active)

    def _assistant_message(self, message):
        self.transcript.append(f"<b>Ved-AI:</b> {self._escape(message)}")

    def _progress(self, message):
        self.status.setText(f"Status: {self._escape(message)}")

    def _error(self, message):
        logger.warning("Application error: %s", message)
        QMessageBox.warning(self, "Ved-AI", message)

    @staticmethod
    def _escape(value):
        return (
            value.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br>")
        )

    def closeEvent(self, event):
        if self.sessions.shutdown():
            event.accept()
        else:
            event.ignore()
