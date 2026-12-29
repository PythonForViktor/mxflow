# tests/unit/core/test_filters.py
"""Перевірки готових фільтрів."""

import pytest

from fakes import FakeMessenger
from mxflow.core.events import HandlerContext, MessageEvent
from mxflow.core.filters import CommandArgs, CommandFilter, RoomFilter, SenderFilter, TextFilter, parse_command
from mxflow.core.routing import BaseHandler, Router


def make_message(body: str) -> MessageEvent:
    """Створює повідомлення з потрібним текстом."""
    return MessageEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id="@viktor:localhost",
        timestamp_ms=1_000,
        body=body,
    )


@pytest.mark.parametrize(
    ("body", "name", "raw"),
    [
        ("!ping", "ping", ""),
        ("  !ping  ", "ping", ""),
        ("!Ping", "ping", ""),
        ("!say Привіт усім", "say", "Привіт усім"),
        ("!say   Привіт", "say", "Привіт"),
        ("!say\nПривіт", "say", "Привіт"),
    ],
)
def test_parse_command(body: str, name: str, raw: str) -> None:
    """Команда ділиться на назву й аргументи."""
    assert parse_command(body) == CommandArgs(name=name, raw=raw)


@pytest.mark.parametrize("body", ["", "   ", "ping", "!", "! ping", "Напиши !ping"])
def test_parse_command_ignores_plain_text(body: str) -> None:
    """Звичайний текст не вважається командою."""
    assert parse_command(body) is None


def test_command_args_items() -> None:
    """Аргументи можна отримати окремими словами."""
    assert CommandArgs(name="add", raw="молоко  хліб").items == ("молоко", "хліб")
    assert CommandArgs(name="add", raw="").items == ()


@pytest.mark.parametrize(
    ("body", "expected"),
    [("!ping", True), ("!P", True), ("!ping зараз", True), ("!pingpong", False), ("ping", False)],
)
async def test_command_filter(body: str, expected: bool) -> None:
    """Фільтр порівнює назву команди цілком і знає інші її назви."""
    assert await CommandFilter("ping", "p").check(make_message(body)) is expected


async def test_command_filter_with_custom_prefix() -> None:
    """Префікс можна замінити, і тоді стандартний не діє."""
    command_filter = CommandFilter("ping", prefix="/")

    assert await command_filter.check(make_message("/ping"))
    assert not await command_filter.check(make_message("!ping"))


@pytest.mark.parametrize(("body", "expected"), [("так", True), (" Так ", True), ("yes", True), ("так, звісно", False)])
async def test_text_filter(body: str, expected: bool) -> None:
    """Текст має збігтися повністю, але регістр і пробіли з країв не важать."""
    assert await TextFilter("так", "yes").check(make_message(body)) is expected


async def test_sender_filter() -> None:
    """Проходять лише події від указаних користувачів."""
    event = make_message("Привіт")

    assert await SenderFilter("@admin:localhost", "@viktor:localhost").check(event)
    assert not await SenderFilter("@admin:localhost").check(event)


async def test_room_filter() -> None:
    """Проходять лише події з указаних кімнат."""
    event = make_message("Привіт")

    assert await RoomFilter("!other:localhost", "!room:localhost").check(event)
    assert not await RoomFilter("!other:localhost").check(event)


class SayHandler(BaseHandler[MessageEvent]):
    """Повторює аргументи команди ``!say``."""

    event_type = MessageEvent
    filters = (CommandFilter("say"), SenderFilter("@viktor:localhost"))

    async def handle(self, context: HandlerContext[MessageEvent]) -> None:
        command = parse_command(context.event.body)
        if command is not None:
            await context.answer(command.raw)


async def test_handler_uses_command_arguments() -> None:
    """Фільтр обирає хендлер, а хендлер дістає аргументи."""
    messenger = FakeMessenger()
    router = Router()
    router.add_handler(SayHandler())

    assert await router.dispatch(make_message("!say Привіт усім"), messenger)
    assert not await router.dispatch(make_message("Привіт усім"), messenger)

    assert [message.text for message in messenger.sent] == ["Привіт усім"]
