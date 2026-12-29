# src/mxflow/core/filters.py
"""Готові фільтри: за командою, текстом, відправником і кімнатою."""

from dataclasses import dataclass

from mxflow.core.events import MatrixEvent, MessageEvent
from mxflow.core.routing import BaseFilter

DEFAULT_PREFIX = "!"


@dataclass(frozen=True, slots=True, kw_only=True)
class CommandArgs:
    """
    Розібрана команда.

    :param name: Назва команди без префікса, малими літерами.
    :param raw: Усе, що написано після назви, або порожній рядок.
    """

    name: str
    raw: str

    @property
    def items(self) -> tuple[str, ...]:
        """
        Ділить аргументи на окремі слова.

        :return: Слова в тому порядку, у якому їх написали.
        """
        return tuple(self.raw.split())


def parse_command(body: str, *, prefix: str = DEFAULT_PREFIX) -> CommandArgs | None:
    """
    Розбирає текст повідомлення на назву команди й аргументи.

    :param body: Текст повідомлення.
    :param prefix: Знак, з якого починається команда.
    :return: Розібрана команда або ``None``, якщо це звичайний текст.
    """
    text = body.strip()
    if not text.startswith(prefix):
        return None
    command = text.removeprefix(prefix)
    if not command or command[0].isspace():
        return None
    name, *rest = command.split(maxsplit=1)
    return CommandArgs(name=name.casefold(), raw=rest[0] if rest else "")


class CommandFilter(BaseFilter[MessageEvent]):
    """Пропускає повідомлення з однією з указаних команд."""

    def __init__(self, name: str, *aliases: str, prefix: str = DEFAULT_PREFIX) -> None:
        """
        Запам'ятовує назви команд.

        :param name: Назва команди без префікса, наприклад ``ping``.
        :param aliases: Інші назви тієї самої команди.
        :param prefix: Знак, з якого починається команда.
        """
        self._names = frozenset(item.casefold() for item in (name, *aliases))
        self._prefix = prefix

    async def check(self, event: MessageEvent) -> bool:
        """
        Перевіряє, чи є повідомлення потрібною командою.

        :param event: Повідомлення, яке перевіряємо.
        :return: ``True``, якщо назва команди збіглася.
        """
        command = parse_command(event.body, prefix=self._prefix)
        return command is not None and command.name in self._names


class TextFilter(BaseFilter[MessageEvent]):
    """Пропускає повідомлення, текст якого повністю збігається з одним із указаних."""

    def __init__(self, text: str, *variants: str) -> None:
        """
        Запам'ятовує тексти. Великі й малі літери не розрізняються.

        :param text: Текст, який шукаємо.
        :param variants: Інші тексти, які теж підходять.
        """
        self._texts = frozenset(item.casefold() for item in (text, *variants))

    async def check(self, event: MessageEvent) -> bool:
        """
        Перевіряє текст, не зважаючи на пробіли з країв.

        :param event: Повідомлення, яке перевіряємо.
        :return: ``True``, якщо текст збігся.
        """
        return event.body.strip().casefold() in self._texts


class SenderFilter(BaseFilter[MatrixEvent]):
    """Пропускає події лише від указаних користувачів."""

    def __init__(self, sender_id: str, *others: str) -> None:
        """
        Запам'ятовує користувачів.

        :param sender_id: Користувач, наприклад ``@viktor:localhost``.
        :param others: Інші користувачі, які теж підходять.
        """
        self._sender_ids = frozenset((sender_id, *others))

    async def check(self, event: MatrixEvent) -> bool:
        """
        Перевіряє, хто надіслав подію.

        :param event: Будь-яка подія Matrix.
        :return: ``True``, якщо відправник є в списку.
        """
        return event.sender_id in self._sender_ids


class RoomFilter(BaseFilter[MatrixEvent]):
    """Пропускає події лише з указаних кімнат."""

    def __init__(self, room_id: str, *others: str) -> None:
        """
        Запам'ятовує кімнати.

        :param room_id: Кімната, наприклад ``!room:localhost``.
        :param others: Інші кімнати, які теж підходять.
        """
        self._room_ids = frozenset((room_id, *others))

    async def check(self, event: MatrixEvent) -> bool:
        """
        Перевіряє, де сталася подія.

        :param event: Будь-яка подія Matrix.
        :return: ``True``, якщо кімната є в списку.
        """
        return event.room_id in self._room_ids
