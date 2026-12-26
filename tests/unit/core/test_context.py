# tests/unit/core/test_context.py
"""Перевірки контексту хендлера."""

import pytest

from fakes import FakeMessenger, SentMessage
from mxflow.core.events import HandlerContext, MemberEvent, Membership, MessageEvent


def make_context(messenger: FakeMessenger, *, thread_id: str | None = None) -> HandlerContext[MessageEvent]:
    """Створює контекст із типовим повідомленням."""
    event = MessageEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id="@viktor:localhost",
        timestamp_ms=1_000,
        body="Привіт",
        thread_id=thread_id,
    )
    return HandlerContext(event=event, messenger=messenger)


@pytest.mark.parametrize("thread_id", [None, "$thread"])
async def test_answer_keeps_room_and_thread(thread_id: str | None) -> None:
    """Відповідь іде в ту саму кімнату й той самий тред."""
    messenger = FakeMessenger()

    sent_id = await make_context(messenger, thread_id=thread_id).answer("Вітаю")

    assert sent_id == "$sent-1"
    assert messenger.sent == [SentMessage(room_id="!room:localhost", text="Вітаю", thread_id=thread_id)]


async def test_answer_to_event_without_thread() -> None:
    """На подію, що не має треду, відповідаємо просто в кімнату."""
    messenger = FakeMessenger()
    event = MemberEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id="@viktor:localhost",
        timestamp_ms=1_000,
        user_id="@mxbot:localhost",
        membership=Membership.JOIN,
    )

    await HandlerContext(event=event, messenger=messenger).answer("Вітаю")

    assert messenger.sent == [SentMessage(room_id="!room:localhost", text="Вітаю", thread_id=None)]


async def test_react_targets_current_event() -> None:
    """Реакція ставиться саме на ту подію, яку обробляємо."""
    messenger = FakeMessenger()

    await make_context(messenger).react("👍")

    assert messenger.reactions == [("!room:localhost", "$event", "👍")]
