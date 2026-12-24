# src/mxflow/core/events.py
"""Події Matrix у вигляді незмінних об'єктів, незалежних від транспорту."""

from dataclasses import dataclass
from enum import StrEnum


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
