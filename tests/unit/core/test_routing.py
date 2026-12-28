# tests/unit/core/test_routing.py
"""Перевірки хендлерів, middleware й роутера."""

from fakes import FakeMessenger
from mxflow.core.events import HandlerContext, MatrixEvent, MemberEvent, Membership, MessageEvent, MessengerProtocol
from mxflow.core.routing import BaseFilter, BaseHandler, BaseMiddleware, NextCall, Router


class BodyFilter(BaseFilter[MessageEvent]):
    """Пропускає повідомлення з точно таким текстом."""

    def __init__(self, body: str) -> None:
        self._body = body

    async def check(self, event: MessageEvent) -> bool:
        return event.body == self._body


class SenderFilter(BaseFilter[MatrixEvent]):
    """Пропускає події лише від указаного користувача."""

    def __init__(self, sender_id: str) -> None:
        self._sender_id = sender_id

    async def check(self, event: MatrixEvent) -> bool:
        return event.sender_id == self._sender_id


class PingHandler(BaseHandler[MessageEvent]):
    """Відповідає Віктору на ``!ping``."""

    event_type = MessageEvent
    filters = (BodyFilter("!ping"), SenderFilter("@viktor:localhost"))

    async def handle(self, context: HandlerContext[MessageEvent]) -> None:
        await context.answer("pong")


class EchoHandler(BaseHandler[MessageEvent]):
    """Повторює будь-яке повідомлення."""

    event_type = MessageEvent

    async def handle(self, context: HandlerContext[MessageEvent]) -> None:
        await context.answer(context.event.body)


class RecordingMiddleware(BaseMiddleware):
    """Записує в журнал, коли подія зайшла й коли вийшла."""

    def __init__(self, name: str, journal: list[str]) -> None:
        self._name = name
        self._journal = journal

    async def process(self, call_next: NextCall, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        self._journal.append(f"{self._name}: до")
        handled = await call_next(event, messenger)
        self._journal.append(f"{self._name}: після")
        return handled


class BlockingMiddleware(BaseMiddleware):
    """Не пропускає далі жодної події."""

    async def process(self, call_next: NextCall, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        return True


def make_message(body: str, *, sender_id: str = "@viktor:localhost") -> MessageEvent:
    """Створює повідомлення з потрібним текстом."""
    return MessageEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id=sender_id,
        timestamp_ms=1_000,
        body=body,
    )


async def test_first_matching_handler_wins() -> None:
    """Подію обробляє лише перший хендлер, який підійшов."""
    messenger = FakeMessenger()
    router = Router()
    router.add_handler(PingHandler())
    router.add_handler(EchoHandler())

    assert await router.dispatch(make_message("!ping"), messenger)

    assert [message.text for message in messenger.sent] == ["pong"]


async def test_router_tries_next_handler() -> None:
    """Якщо перший хендлер не підійшов, роутер пробує наступний."""
    messenger = FakeMessenger()
    router = Router()
    router.add_handler(PingHandler())
    router.add_handler(EchoHandler())

    assert await router.dispatch(make_message("Привіт"), messenger)

    assert [message.text for message in messenger.sent] == ["Привіт"]


async def test_all_filters_must_pass() -> None:
    """Досить одного фільтра, що не пропустив, і хендлер мовчить."""
    messenger = FakeMessenger()
    router = Router()
    router.add_handler(PingHandler())

    assert not await router.dispatch(make_message("!ping", sender_id="@guest:localhost"), messenger)

    assert messenger.sent == []


async def test_handler_ignores_other_event_types() -> None:
    """Хендлер повідомлень не отримує події інших видів."""
    messenger = FakeMessenger()
    router = Router()
    router.add_handler(EchoHandler())
    event = MemberEvent(
        event_id="$event",
        room_id="!room:localhost",
        sender_id="@viktor:localhost",
        timestamp_ms=1_000,
        user_id="@mxbot:localhost",
        membership=Membership.JOIN,
    )

    assert not await router.dispatch(event, messenger)

    assert messenger.sent == []


async def test_middlewares_run_in_order() -> None:
    """Перша додана middleware починає першою, а закінчує останньою."""
    messenger = FakeMessenger()
    journal: list[str] = []
    router = Router()
    router.add_middleware(RecordingMiddleware("зовнішня", journal))
    router.add_middleware(RecordingMiddleware("внутрішня", journal))
    router.add_handler(EchoHandler())

    assert await router.dispatch(make_message("Привіт"), messenger)

    assert journal == ["зовнішня: до", "внутрішня: до", "внутрішня: після", "зовнішня: після"]
    assert [message.text for message in messenger.sent] == ["Привіт"]


async def test_middleware_can_stop_event() -> None:
    """Якщо middleware не викликала наступну ланку, хендлер події не бачить."""
    messenger = FakeMessenger()
    router = Router()
    router.add_middleware(BlockingMiddleware())
    router.add_handler(EchoHandler())

    assert await router.dispatch(make_message("Привіт"), messenger)

    assert messenger.sent == []


async def test_nested_router_stops_after_first_match() -> None:
    """Якщо спрацював вкладений роутер, наступні хендлери мовчать."""
    messenger = FakeMessenger()
    commands = Router()
    commands.add_handler(PingHandler())
    router = Router()
    router.include_router(commands)
    router.add_handler(EchoHandler())

    assert await router.dispatch(make_message("!ping"), messenger)
    assert await router.dispatch(make_message("Привіт"), messenger)

    assert [message.text for message in messenger.sent] == ["pong", "Привіт"]


async def test_nested_middleware_wraps_only_its_router() -> None:
    """Middleware вкладеного роутера не бачить подій, які перехопили раніше."""
    messenger = FakeMessenger()
    journal: list[str] = []
    nested = Router()
    nested.add_middleware(RecordingMiddleware("вкладена", journal))
    nested.add_handler(EchoHandler())
    router = Router()
    router.add_handler(PingHandler())
    router.include_router(nested)

    assert await router.dispatch(make_message("!ping"), messenger)
    assert journal == []

    assert await router.dispatch(make_message("Привіт"), messenger)
    assert journal == ["вкладена: до", "вкладена: після"]
