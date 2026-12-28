# src/mxflow/core/routing.py
"""Маршрутизація подій: фільтри, хендлери, middleware й роутер."""

from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from functools import partial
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


type NextCall = Callable[[MatrixEvent, MessengerProtocol], Awaitable[bool]]


class BaseMiddleware(ABC):
    """Обгортка навколо роутера: виконує код до та після обробки події."""

    @abstractmethod
    async def process(self, call_next: NextCall, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Обробляє подію на шляху до хендлерів.

        Щоб пропустити подію далі, треба викликати ``call_next`` і повернути його результат.

        :param call_next: Наступна ланка: інша middleware або самі хендлери.
        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо подію оброблено й далі її пропонувати не треба.
        """


class Router:
    """Проводить подію крізь middleware й віддає першому, хто її прийме: хендлеру або вкладеному роутеру."""

    def __init__(self) -> None:
        """Створює порожній роутер."""
        self._routes: list[Route] = []
        self._middlewares: list[BaseMiddleware] = []

    def add_handler(self, handler: Route) -> None:
        """
        Додає хендлер у кінець черги.

        :param handler: Хендлер, якому пропонуватимемо події.
        """
        self._routes.append(handler)

    def include_router(self, router: Router) -> None:
        """
        Додає вкладений роутер у кінець тієї самої черги.

        :param router: Роутер зі своїми хендлерами й middleware.
        """
        self._routes.append(router)

    def add_middleware(self, middleware: BaseMiddleware) -> None:
        """
        Додає middleware. Перша додана стоїть зовні, остання — найближче до хендлерів.

        :param middleware: Обгортка для всіх подій цього роутера.
        """
        self._middlewares.append(middleware)

    async def dispatch(self, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Проводить подію крізь усі middleware до хендлерів.

        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо подію оброблено, ``False``, якщо вона нікому не підійшла.
        """
        call_next: NextCall = self._dispatch_to_routes
        for middleware in reversed(self._middlewares):
            call_next = partial(middleware.process, call_next)
        return await call_next(event, messenger)

    async def _dispatch_to_routes(self, event: MatrixEvent, messenger: MessengerProtocol) -> bool:
        """
        Віддає подію першому, хто її прийме.

        :param event: Будь-яка подія Matrix.
        :param messenger: Засіб надсилання повідомлень і реакцій.
        :return: ``True``, якщо подію оброблено.
        """
        for route in self._routes:
            if await route.dispatch(event, messenger):
                return True
        return False
