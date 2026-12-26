# tests/fakes.py
"""Підставні об'єкти для тестів без мережі."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class SentMessage:
    """Запис про одне надіслане повідомлення."""

    room_id: str
    text: str
    thread_id: str | None


@dataclass(slots=True)
class FakeMessenger:
    """Замість надсилання на сервер запам'ятовує всі виклики."""

    sent: list[SentMessage] = field(default_factory=list)
    edits: list[tuple[str, str, str]] = field(default_factory=list)
    reactions: list[tuple[str, str, str]] = field(default_factory=list)

    async def send_markdown(self, room_id: str, text: str, *, thread_id: str | None = None) -> str:
        """Запам'ятовує повідомлення й повертає його вигаданий id."""
        self.sent.append(SentMessage(room_id=room_id, text=text, thread_id=thread_id))
        return f"$sent-{len(self.sent)}"

    async def edit_markdown(self, room_id: str, event_id: str, text: str) -> None:
        """Запам'ятовує редагування."""
        self.edits.append((room_id, event_id, text))

    async def send_reaction(self, room_id: str, event_id: str, key: str) -> None:
        """Запам'ятовує реакцію."""
        self.reactions.append((room_id, event_id, key))
