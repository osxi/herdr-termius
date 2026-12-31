"""Logs to standard error, and loads `logging` only then: that is a tenth of a quiet hook's time."""

from typing import Optional

_format: Optional[str] = None


def use_format(text: str) -> None:
    """Set how messages look, in the style of `logging`. Without it, only the message is printed."""
    global _format
    _format = text


class Log:
    def __init__(self, name: str):
        self.name = name

    def warning(self, message: str, *args: object) -> None:
        self._logger().warning(message, *args)

    def error(self, message: str, *args: object) -> None:
        self._logger().error(message, *args)

    def _logger(self):
        import logging

        if _format:
            logging.basicConfig(format=_format)
        return logging.getLogger(self.name)
