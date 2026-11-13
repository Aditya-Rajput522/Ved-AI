import logging
import re

_SECRET = re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*[^\s,;]+")


class RedactingFilter(logging.Filter):
    def filter(self, record):
        message = record.getMessage()
        record.msg = _SECRET.sub(r"\1=[REDACTED]", message)
        record.args = ()
        return True


def configure_diagnostics():
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    logging.basicConfig(
        level=logging.INFO,
        handlers=[handler],
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
