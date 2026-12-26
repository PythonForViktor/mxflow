# src/mxflow/core/events.py
"""Події Matrix у вигляді незмінних об'єктів, незалежних від транспорту."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class Membership(StrEnum):
    """Стан участі користувача в кімнаті."""

    INVITE = "invite"
    JOIN = "join"
    KNOCK = "knock"
    LEAVE = "leave"
    BAN = "ban"


@dataclass(frozen=True, slots=True, kw_only=True)
class MatrixEvent:
    """
    Спільні поля всіх подій.

    :param event_id: Ідентифікатор події, наприклад ``$abc``.
    :param room_id: Ідентифікатор кімнати, наприклад ``!room:localhost``.
    :param sender_id: Хто надіслав подію, наприклад ``@viktor:localhost``.
    :param timestamp_ms: Час відправлення в мілісекундах від 1970-01-01 UTC.
    """

    event_id: str
    room_id: str
    sender_id: str
    timestamp_ms: int


@dataclass(frozen=True, slots=True, kw_only=True)
class MessageEvent(MatrixEvent):
    """
    Текстове повідомлення.

    :param body: Текст повідомлення.
    :param thread_id: Коренева подія треду або ``None``, якщо повідомлення поза тредом.
    """

    body: str
    thread_id: str | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class ReactionEvent(MatrixEvent):
    """
    Реакція на іншу подію.

    :param target_event_id: Подія, на яку поставили реакцію.
    :param key: Сама реакція, зазвичай емодзі.
    """

    target_event_id: str
    key: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MemberEvent(MatrixEvent):
    """
    Зміна участі користувача в кімнаті.

    :param user_id: Чия участь змінилася. Може не збігатися з ``sender_id``.
    :param membership: Новий стан участі.
    """

    user_id: str
    membership: Membership


class MessengerProtocol(Protocol):
    """Що ядро вміє робити в Matrix. Реалізацію надає адаптер."""

    async def send_markdown(self, room_id: str, text: str, *, thread_id: str | None = None) -> str:
        """
        Надсилає повідомлення.

        :param room_id: Кімната, куди надіслати.
        :param text: Текст у форматі Markdown.
        :param thread_id: Коренева подія треду або ``None``, якщо надсилати поза тредом.
        :return: Ідентифікатор надісланої події.
        """
        ...

    async def edit_markdown(self, room_id: str, event_id: str, text: str) -> None:
        """
        Замінює текст раніше надісланого повідомлення.

        :param room_id: Кімната з повідомленням.
        :param event_id: Повідомлення, яке треба змінити.
        :param text: Новий текст у форматі Markdown.
        """
        ...

    async def send_reaction(self, room_id: str, event_id: str, key: str) -> None:
        """
        Ставить реакцію на подію.

        :param room_id: Кімната з подією.
        :param event_id: Подія, на яку поставити реакцію.
        :param key: Сама реакція, зазвичай емодзі.
        """
        ...


@dataclass(frozen=True, slots=True, kw_only=True)
class HandlerContext[EventT: MatrixEvent]:
    """
    Усе, що отримує хендлер: подія та спосіб на неї відповісти.

    :param event: Подія, яку обробляємо.
    :param messenger: Засіб надсилання повідомлень і реакцій.
    """

    event: EventT
    messenger: MessengerProtocol

    async def answer(self, text: str) -> str:
        """
        Відповідає в ту саму кімнату, а якщо повідомлення було в треді, то в той самий тред.

        :param text: Текст у форматі Markdown.
        :return: Ідентифікатор надісланої події.
        """
        thread_id = self.event.thread_id if isinstance(self.event, MessageEvent) else None
        return await self.messenger.send_markdown(self.event.room_id, text, thread_id=thread_id)

    async def react(self, key: str) -> None:
        """
        Ставить реакцію на подію, яку обробляємо.

        :param key: Сама реакція, зазвичай емодзі.
        """
        await self.messenger.send_reaction(self.event.room_id, self.event.event_id, key)
