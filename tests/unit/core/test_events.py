# tests/unit/core/test_events.py
"""Перевірки подій ядра."""

from dataclasses import FrozenInstanceError

import pytest

from mxflow.core.events import MatrixEvent, MessageEvent


def make_message() -> MessageEvent:
    """Створює типове повідомлення для тестів."""
    return MessageEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id="@viktor:localhost",
        timestamp_ms=1_000,
        body="Привіт",
    )


def test_message_is_matrix_event() -> None:
    """Повідомлення є подією Matrix і за замовчуванням не належить треду."""
    event = make_message()

    assert isinstance(event, MatrixEvent)
    assert event.thread_id is None


def test_events_are_compared_by_value() -> None:
    """Дві події з однаковими полями рівні."""
    assert make_message() == make_message()


@pytest.mark.parametrize("field", ["body", "room_id"])
def test_event_is_immutable(field: str) -> None:
    """Поля події не можна змінити: ні власні, ні успадковані."""
    event = make_message()

    with pytest.raises(FrozenInstanceError):
        setattr(event, field, "інше")
