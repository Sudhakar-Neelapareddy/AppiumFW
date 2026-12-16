"""Best-effort redaction for framework log output, including tracebacks."""

import logging
import os
import re

_KEY = r"(?:password|passwd|api[_-]?key|access[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|authorization|cookie|set-cookie|pat)"
_PAIR = re.compile(
    r"(?i)([\"\']?" + _KEY + r"[\"\']?\s*[:=]\s*)(?:\"[^\"\n]*\"|\'[^\'\n]*\'|[^\s,;}&]+)"
)
_HEADER = re.compile(r"(?im)((?:authorization|cookie|set-cookie)\s*:\s*)[^\r\n]+")
_BEARER = re.compile(r"(?i)\b(Bearer|Basic)\s+[A-Za-z0-9+/=._~-]+")
_URL = re.compile(r"(https?://)[^\s/@]+:[^\s/@]+@")


def redact(text, environ=None):
    environ = os.environ if environ is None else environ
    values = {
        value
        for key, value in environ.items()
        if value
        and len(value) >= 4
        and re.search(r"(?i)(password|passwd|token|secret|api_?key|access_?key|_pat$)", key)
    }
    for value in sorted(values, key=len, reverse=True):
        text = text.replace(value, "[REDACTED]")
    text = _HEADER.sub(r"\1[REDACTED]", text)
    text = _BEARER.sub(r"\1 [REDACTED]", text)
    text = _URL.sub(r"\1[REDACTED]@", text)
    return _PAIR.sub(r"\1[REDACTED]", text)


class RedactingFormatter(logging.Formatter):
    def format(self, record):
        return redact(super().format(record))
