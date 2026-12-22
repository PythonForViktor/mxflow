# tests/unit/test_package.py
"""Перевірки, що пакет встановлено й він імпортується."""

import mxflow


def test_version_is_available() -> None:
    """Пакет повідомляє свою версію з метаданих."""
    assert mxflow.__version__ == "0.1.0"
