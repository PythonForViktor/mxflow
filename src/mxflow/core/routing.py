# src/mxflow/core/routing.py
"""Маршрутизація подій: фільтри, хендлери й роутер."""

from abc import ABC, abstractmethod
from typing import Protocol

from mxflow.core.events import HandlerContext, MatrixEvent, MessengerProtocol


class BaseFilter[EventT: MatrixEvent](ABC):
    """Умова, за якою вирішуємо, чи підходить подія хендлеру."""

    @abstractmethod
    async def check(self, event: EventT) -> bool:
        """
        Перевіряє подію.

        :param event: Подія, яку перевіряємо.
        :return: ``True``, якщо подія підходить.
        """


class BaseHandler[EventT: MatrixEvent](ABC):
    """
    Основа для всіх хендлерів.

    Нащадок указує ``event_type``, за потреби ``filters`` і пише метод ``handle``.
    """

    event_type: type[EventT]
    filters: tuple[BaseFilter[EventT], ...] = ()

    @abstractmethod
    async def handle(self, context: HandlerContext[EventT]) -> None:
        """
        Обробляє подію, яка пройшла всі перевірки.

        :param context: Подія та спосіб на неї відповісти.
        """

    async def dispatch(self, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Обробляє подію, якщо вона підходить за типом і фільтрами.

        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо хендлер спрацював.
        """
        if not isinstance(event, self.event_type):
            return False
        for event_filter in self.filters:
            if not await event_filter.check(event):
                return False
        await self.handle(HandlerContext(event=event, messenger=messenger))
        return True


class Route(Protocol):
    """Усе, чому роутер може запропонувати подію."""

    async def dispatch(self, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Пробує обробити подію.

        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо подію оброблено.
        """
        ...


class Router:
    """Пропонує подію хендлерам по черзі й зупиняється на першому, що спрацював."""

    def __init__(self) -> None:
        """Створює роутер без хендлерів."""
        self._routes: list[Route] = []

    def add_handler(self, handler: Route) -> None:
        """
        Додає хендлер у кінець черги.

        :param handler: Хендлер, якому пропонуватимемо події.
        """
        self._routes.append(handler)

    async def dispatch(self, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Віддає подію першому хендлеру, який її прийме.

        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо подію оброблено, ``False``, якщо вона нікому не підійшла.
        """
        for route in self._routes:
            if await route.dispatch(event, messenger):
                return True
        return False
