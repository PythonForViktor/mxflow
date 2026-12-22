# План проєкту `mxflow v0.1.0`

**`mxflow`** — ООП-фреймворк для розробки Matrix-ботів на **Python 3.14+** (аналог `aiogram 3` за ергономікою, але зі строгою композицією, `Protocol`-контрактами, ізольованим транспортом та без `typing.Any`).

* **Цільовий темп:** \~6–8 тижнів (15–20 год/тиждень).
* **Формат роботи:** 1 етап = 1–3 невеликих PR + code review.

---

## 1. Стек та межі MVP (`v0.1.0`)

| Компонент | Вибір / версія | Роль у проєкті |
| :--- | :--- | :--- |
| **Мова та пакетний менеджер** | Python **3.14+** (`3.14.11`), `uv` | Сучасний runtime (PEP 649/749 без `from __future__ import annotations`, підтримка до 2030 року) та швидке керування залежностями |
| **Matrix-транспорт + E2EE** | `matrix-nio[e2e]>=0.26.0`, `vodozemac>=0.10.0` | Транспорт і Rust-криптоядро (готові wheels без `libolm` та компіляторів C++) |
| **Markdown → HTML** | `markdown-it-py>=4.4.0` | Безпечний парсер CommonMark 0.31 (`html=False`) |
| **Асинхронна БД (MVP)** | `aiosqlite>=0.22.1` | Персистентний стан FSM, активних меню та `next_batch` |
| **Валідація меж (екстра `[pydantic]`)** | `pydantic>=2.14`, `pydantic-settings>=2.16` | Конфіг `.env` (`SecretStr`) та сувора JSON-серіалізація станів у прикладному шарі |
| **Якість коду та тести** | `ruff`, `mypy --strict`, `pytest`, `pytest-asyncio>=1.5.0` | Лінтинг, форматування, статична типізація, unit- та інтеграційні тести |
| **Локальний стенд** | Docker Compose: `matrixdotorg/synapse` (`8008`) + Element Web | Ізольована перевірка E2EE, реакцій та `m.replace` |

### Що свідомо НЕ входить у `v0.1.0`

* Cross-Signing, Secure Backup та інтерактивна верифікація емодзі (обмеження `matrix-nio 0.26.0` та регресія `#567`).
* `MautrixAdapter` та режим Appservice (`IntentAPI`) — виноситься у `v0.2` як окремий адаптер під той самий `MessengerProtocol`.
* Redis / PostgreSQL-сховища (проєктуємо `Protocol`, у MVP реалізуємо лише `Memory` + `SQLite`).
* Кастомні DI-контейнери, метакласи, Matrix Widgets та чернетки `MSC4604` (їм залишаємо чистий інтерфейс у `ui/menu.py`).

---

## 2. Цільова структура репозиторію

```text
mxflow/
├── pyproject.toml
├── uv.lock
├── .env.example
├── .github/workflows/ci.yml
├── docker/
│   ├── docker-compose.yml
│   ├── homeserver.template.yaml
│   └── element-config.json
├── src/
│   ├── mxflow/
│   │   ├── __init__.py
│   │   ├── py.typed
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── events.py          # MatrixEvent, MessageEvent, ReactionEvent, Protocols, Context
│   │   │   ├── routing.py         # BaseFilter, BaseHandler, BaseMiddleware, Router
│   │   │   └── filters.py         # CommandFilter, TextFilter, SenderFilter, RoomFilter
│   │   ├── middlewares/
│   │   │   ├── __init__.py
│   │   │   ├── logging.py         # LoggingMiddleware
│   │   │   └── error_boundary.py  # ErrorBoundaryMiddleware
│   │   ├── fsm/
│   │   │   ├── __init__.py
│   │   │   ├── states.py          # State, StatesGroup, StateFilter
│   │   │   ├── context.py         # FSMContext, FSMKey
│   │   │   └── storage/
│   │   │       ├── base.py        # BaseFSMStorage Protocol
│   │   │       ├── memory.py      # MemoryFSMStorage
│   │   │       └── sqlite.py      # SQLiteFSMStorage (aiosqlite)
│   │   ├── ui/
│   │   │   ├── __init__.py
│   │   │   ├── menu.py            # MenuOption, MenuScreen, MenuController
│   │   │   └── storage.py         # MenuStateStoreProtocol, InMemory + SQLite
│   │   └── adapters/
│   │       ├── __init__.py
│   │       └── nio/
│   │           ├── __init__.py
│   │           ├── adapter.py     # MatrixNioAdapter (AsyncClient + lifecycle)
│   │           ├── mapper.py      # Перетворення nio events → DTO (чисті функції)
│   │           ├── formatter.py   # markdown-it-py → safe HTML (html=False)
│   │           └── sync_store.py  # Персистентний next_batch (anti-replay)
│   └── demo_bot/
│       ├── __init__.py
│       ├── config.py              # BotSettings (pydantic-settings, SecretStr)
│       ├── handlers/
│       │   ├── system.py          # !ping, !roominfo
│       │   ├── menu_demo.py       # Багаторівневе меню + текстовий fallback
│       │   └── wizard.py          # FSM-майстер (3 кроки)
│       └── main.py                # Composition Root (збірка залежностей + shutdown)
├── tests/
│   ├── unit/
│   │   ├── core/
│   │   ├── fsm/
│   │   ├── ui/
│   │   └── adapters/
│   └── integration/
│       └── test_synapse_e2e.py    # Маркер @pytest.mark.integration
└── docs/
    ├── architecture.md
    └── adr/
```

---

## 3. Архітектурні правила та стандарти коду

### Правила залежностей (Dependency Rule)

* **`mxflow.core`** — **лише стандартна бібліотека Python** (жодного `nio`, `aiosqlite`, `pydantic` чи `markdown_it`).
* **`mxflow.middlewares`, `mxflow.fsm`, `mxflow.ui`** — імпортують `mxflow.core` та власний вузький бекенд (`aiosqlite` лише в `storage/sqlite.py`).
* **`mxflow.adapters.nio`** — єдиний пакет, якому дозволено імпортувати `nio` і `vodozemac`.
* **`demo_bot`** — точка збірки (Composition Root): інжектує сервіси та адаптер через конструктори `__init__`.

### Обов'язкові стандарти коду

1. Перший рядок кожного `.py`-файлу — коментар із відносним шляхом (`# src/mxflow/core/events.py`).
2. Python 3.14+ типізація: `int | None`, `list[str]`, PEP 695 generics (`class BaseHandler[EventT: MatrixEvent](ABC)`). Без `from __future__ import annotations`, `typing.Any`, `Optional`, `List`, `Dict`, `Union`.
3. Обов'язкові Type Guards (`if value is not None:`, `isinstance(...)`) перед доступом до атрибутів.
4. Незмінні DTO у ядрі — `@dataclass(frozen=True, slots=True)`. `pydantic.BaseModel` — лише на зовнішніх межах (конфіги, вебхуки, JSON-серіалізація).
5. Жодних «магічних чисел» — усі ліміти та таймаути виносяться в константи на рівні модуля.
6. Детальні українські docstrings (`:param:`, `:return:`) для всіх класів і публічних методів; коментарі українською мовою.

---

## 4. Дорожня карта реалізації

| Етап | Назва | Оцінка | Ключовий результат |
| :--- | :--- | :--- | :--- |
| **0** | Підготовка та стенд | 3–4 дні | `uv` + CI + локальний Synapse і Element Web |
| **1** | Чисте ядро (`mxflow.core`) | 4–5 днів | DTO, `Protocol`, `Router`, фільтри, unit-тести без мережі |
| **2** | `MatrixNioAdapter` | 5–7 днів | Підключення до Synapse, E2EE, anti-replay, `m.replace`, реакції |
| **3** | Middleware і базовий `demo_bot` | 4–5 днів | `BotSettings`, `Logging`/`ErrorBoundary`, `!ping`, graceful shutdown |
| **4** | ООП FSM + SQLite | 5–6 днів | `State`, `StatesGroup`, `FSMContext`, `SQLiteFSMStorage` |
| **5** | Багаторівневе меню (`mxflow.ui`) | 5–6 днів | `MenuController`, реакції `1️⃣`–`9️⃣` + `⬅️`, текстовий fallback |
| **6** | Еталонний бот та інтеграція | 4–5 днів | Спільний сценарій, перевірка E2EE і рестартів проти Synapse |
| **7** | Документація і реліз `v0.1.0` | 3–4 дні | `README.md`, ADR, `uv build`, тег `v0.1.0` |

### Етап 0 — Інфраструктура, тулінг та локальний стенд *(3–4 дні)*

* **Завдання:**
  1. Ініціалізувати репозиторій через `uv init --lib --package`, зафіксувати `uv python pin 3.14`.
  2. Налаштувати `pyproject.toml` (залежності, опціональну екстру `[pydantic]`, `ruff` із `target-version = "py314"`, `mypy --strict` із `python_version = "3.14"`, `pytest`).
  3. Налаштувати `.github/workflows/ci.yml` (`ruff check`, `ruff format --check`, `mypy src tests`, `pytest -m "not integration"` на Python 3.14 + експериментальна перевірка на 3.15).
  4. Підняти `docker/docker-compose.yml` із `matrixdotorg/synapse` (SQLite) та Element Web, створити тестового користувача й бота, отримати постійні `access_token` і `device_id`.
  5. Оформити `.env.example` і додати `.env`, `crypto_store/`, `*.sqlite3` у `.gitignore`.
* **Acceptance Criteria:** `uv sync --all-extras` виконується чисто; CI зелений; Element Web підключається до `http://localhost:8008`.
* **Фокус рев'ю:** відсутність закомічених секретів; `pydantic` винесений в екстру; healthcheck та named volumes у Docker Compose.

### Етап 1 — Чисте ядро `mxflow.core` *(4–5 днів)*

* **Завдання:**
  1. `events.py`: `MatrixEvent`, `MessageEvent`, `ReactionEvent`, `MemberEvent`, `MessengerProtocol`, `HandlerContext`.
  2. `routing.py`: `BaseFilter`, `BaseHandler`, `BaseMiddleware`, `Router` (`include_router`, зупинка на першому спрацюванні).
  3. `filters.py`: `CommandFilter` (парсинг префікса та `CommandArgs`), `TextFilter`, `SenderFilter`, `RoomFilter`.
  4. Unit-тести з `FakeMessenger`: порядок `Middleware`, вкладені роутери, невідповідність типів подій, edge cases команд.
* **Acceptance Criteria:** нуль сторонніх імпортів у `mxflow.core`; покриття >= 95%; `mypy --strict` без `# type: ignore`.
* **Фокус рев'ю:** відсутність бага пізнього зв'язування в циклі `Middleware`; незмінність DTO; SRP у `CommandFilter`.

### Етап 2 — `MatrixNioAdapter` та Error Boundary *(5–7 днів)*

* **Завдання:**
  1. `formatter.py`: конвертація Markdown → HTML через `markdown-it-py` з `html=False` + захист від `@room`.
  2. `mapper.py`: чисті функції `nio` event → `mxflow`-DTO (з витягом `m.relates_to` для тредів і реакцій).
  3. `sync_store.py`: атомарне збереження `next_batch` (тимчасовий файл + `os.replace`).
  4. `adapter.py`: обгортка над `nio.AsyncClient` (`store_path`, `device_id`, `restore_login`), Error Boundary для винятків `vodozemac 0.10.0` (`SessionCreationException`, `OlmEncryptionException`, `PkDecodeException`), anti-replay фільтр, `send_markdown`, `edit_markdown` (`m.replace`), `send_reaction`, коректний `close()`.
  5. Unit-тести для `mapper.py`, `formatter.py`, `sync_store.py` і сценаріїв помилок в `adapter.py`.
* **Acceptance Criteria:** бот не відповідає на власні повідомлення й історію після рестарту; виняток криптоядра не валить цикл `/sync`.
* **Фокус рев'ю:** використання `access_token` + стабільний `device_id` замість логіна по паролю; перевірка `isinstance(response, RoomSendError)` після кожного мережевого виклику `nio`.

### Етап 3 — Middleware та мінімальний робочий `demo_bot` *(4–5 днів)*

* **Завдання:**
  1. `LoggingMiddleware` (час, `room_id`, `sender_id`, тип події — без логування приватного тексту).
  2. `ErrorBoundaryMiddleware` (безпечне повідомлення користувачу, лог traceback із `event_id`).
  3. `demo_bot/config.py`: `BotSettings` через `pydantic-settings` (`SecretStr`, валідатор `@local:domain`, `extra="forbid"`, `frozen=True`).
  4. `demo_bot/handlers/system.py`: `PingHandler`, `RoomInfoHandler`.
  5. `demo_bot/main.py`: Composition Root із `SIGINT`/`SIGTERM` та `try ... finally: await adapter.close()`.
* **Acceptance Criteria:** бот відповідає на `!ping` і `!roominfo` в E2EE та звичайних кімнатах; завершується без `Unclosed client session`.
* **Фокус рев'ю:** `SecretStr` не розпаковується у логи; `ErrorBoundary` зареєстрований зовні `Logging`.

### Етап 4 — ООП FSM та SQLite-сховище *(5–6 днів)*

* **Завдання:**
  1. `states.py`: `State`, `StatesGroup`, `StateFilter`.
  2. `context.py`: `FSMKey(room_id, user_id)`, `FSMContext` (`get_state`, `set_state`, `get_data`, `update_data`, `clear`).
  3. `storage/base.py`: `BaseFSMStorage` (`Protocol`).
  4. `storage/memory.py` та `storage/sqlite.py` (`aiosqlite`, WAL-режим, JSON-серіалізація).
  5. Параметризовані контрактні тести для обох реалізацій сховища.
* **Acceptance Criteria:** стан зберігається між перезапусками; дані ізольовані по `(room_id, user_id)`.
* **Фокус рев'ю:** параметризовані SQL-запити; атомарний `INSERT ... ON CONFLICT DO UPDATE`; єдине довгоживуче з'єднання до SQLite.

### Етап 5 — Багаторівневе меню (`mxflow.ui`) *(5–6 днів)*

* **Завдання:**
  1. `menu.py`: `MenuOption`, `MenuScreen` (валідація в `__post_init__`), `MenuController`, `ActiveMenuState`.
  2. `ui/storage.py`: `InMemoryMenuStateStore` та `SQLiteMenuStateStore`.
  3. Хендлери-містки: `ReactionMenuHandler` (`1️⃣`–`9️⃣`, `⬅️`) та `TextMenuFallbackHandler` (вибір цифрою).
  4. Unit-тести: переходи, повернення назад, `owner_id`, захист від самотригерінгу, відсутність дублювання емодзі.
* **Acceptance Criteria:** натискання реакції оновлює повідомлення через `m.replace`; меню залишається активним після рестарту бота; вибір цифрою працює як fallback.
* **Фокус рев'ю:** незалежність `MenuOption` від механізму реакцій (готовність до майбутнього `MSC4604`).

### Етап 6 — Еталонний бот та інтеграційні тести *(4–5 днів)*

* **Завдання:**
  1. Повний сценарій у `demo_bot`: `!menu` (2–3 рівні) → 3-кроковий FSM-майстер (із `!cancel` і валідацією) → підсумковий HTML-звіт.
  2. `tests/integration/test_synapse_e2e.py` проти Docker Synapse (E2EE, реакції, `m.replace`, рестарт зі збереженням `next_batch` і `crypto_store`).
* **Acceptance Criteria:** сценарій стабільно проходить в Element Web і в E2EE-кімнаті; бот не втрачає сесію після рестарту.
* **Фокус рев'ю:** явні таймаути замість `asyncio.sleep(...)`; відсутність витоку стану між тестами.

### Етап 7 — Документація, збірка та реліз `v0.1.0` *(3–4 дні)*

* **Завдання:**
  1. `README.md` (швидкий старт за 5 хвилин, приклад бота, відомі обмеження `matrix-nio 0.26.0`).
  2. `docs/architecture.md` + 3 ADR (*чому `matrix-nio` замість `mautrix`*, *чому реакції + `m.replace`*, *чому `dataclass` у ядрі та `pydantic` на межах*).
  3. `uv build` (перевірка наявності `py.typed` у wheel), changelog та тег `v0.1.0`.
* **Acceptance Criteria:** інший розробник розгортає проєкт і запускає тести виключно за `README.md`.

---

## 5. Definition of Done (DoD) та протокол code review

1. **Розмір PR:** 1 PR = 1 логічна задача (\~150–350 рядків без тестів).
2. **Обов'язковий локальний прогін перед здачею:**

   ```bash
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy src tests
   uv run pytest -m "not integration"
   ```
3. **Формат здачі на рев'ю:**
   * *Етап / задача* (напр., «Етап 1 — `core/routing.py`»).
   * *Змінені файли* (повний код без `...`).
   * *Вивід перевірок* (`ruff`, `mypy`, `pytest`).
   * *Питання / блокери*.
4. **Правило 30 хвилин:** при блокуванні понад 30 хвилин — стоп і мінімальний відтворюваний приклад + повний traceback.
5. **Категорії фідбеку:** **Critical** (баги, безпека, витоки ресурсів), **Architecture** (SRP, межі шарів, типи), **Improvement** (читабельність, ідіоматичний Python).