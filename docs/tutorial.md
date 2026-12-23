# Самовчитель: створення фреймворку `mxflow v0.1.0` крок за кроком

> Цей документ пишеться паралельно з розробкою. Кожен крок містить:
> **що** робимо, **навіщо** це потрібно, **як** саме це зробити, і **як перевірити**, що все вийшло.
> Базовий план проєкту — у файлі `план-проєкту-mxflow-v0-1-0.md`.

---

## Зміст

- [Як користуватися самовчителем](#як-користуватися-самовчителем)
- [Етап 0 — Підготовка та стенд](#етап-0--підготовка-та-стенд)
  - [Крок 0.1 — Перевірка робочого середовища](#крок-01--перевірка-робочого-середовища)
  - [Крок 0.2 — VS Code: робота через WSL та розширення](#крок-02--vs-code-робота-через-wsl-та-розширення)
  - [Крок 0.3 — Перейменування теки проєкту](#крок-03--перейменування-теки-проєкту)
  - [Крок 0.4 — Налаштування git та доступу до GitHub](#крок-04--налаштування-git-та-доступу-до-github)
  - [Крок 0.5 — Ініціалізація проєкту через `uv`](#крок-05--ініціалізація-проєкту-через-uv)
  - [Крок 0.6 — `.gitignore`, перший коміт і репозиторій на GitHub](#крок-06--gitignore-перший-коміт-і-репозиторій-на-github)
  - [Крок 0.7 — Залежності, `ruff`, `mypy`, `pytest` і перший Pull Request](#крок-07--залежності-ruff-mypy-pytest-і-перший-pull-request)
  - [Крок 0.8 — CI: автоматичні перевірки на GitHub Actions](#крок-08--ci-автоматичні-перевірки-на-github-actions)
  - [Крок 0.9 — Захист гілки `main`](#крок-09--захист-гілки-main)
  - [Крок 0.10 — Тестовий сервер: Synapse та Element Web у Docker](#крок-010--тестовий-сервер-synapse-та-element-web-у-docker)
  - [Крок 0.11 — Токен бота, `.env` і `.env.example`](#крок-011--токен-бота-env-і-envexample)

---

## Як користуватися самовчителем

**Ролі.** Наставник пояснює кроки й перевіряє результат, розробник сам пише код і виконує команди.
Так матеріал засвоюється значно краще, ніж при копіюванні готового коду.

**Цикл одного кроку:**

1. Прочитати пояснення «навіщо» — без нього подальші рішення виглядатимуть довільними.
2. Виконати дії у VS Code / терміналі.
3. Запустити команди перевірки й переконатися, що результат збігається з очікуваним.
4. Якщо щось не так — дивитися розділ «Типові проблеми» кроку або зупинитися за **правилом 30 хвилин**
   (див. план, розділ 5): зібрати повний вивід помилки та мінімальний приклад.

**Позначення:**

- `$ команда` — команда, яку треба виконати в терміналі (символ `$` не вводиться).
- 💡 — пояснення «чому саме так».
- ⚠️ — типова пастка.

---

## Етап 0 — Підготовка та стенд

**Мета етапу:** отримати робоче середовище, в якому один і той самий набір команд
(`ruff`, `mypy`, `pytest`) однаково працює і локально, і в CI, а також мати локальний
Matrix-сервер (Synapse) з веб-клієнтом (Element Web) для ручних і інтеграційних перевірок.

💡 **Чому інфраструктура йде першою.** Якщо почати з коду, то лінтер, строга типізація й тести
додаватимуться «заднім числом» — і доведеться виправляти сотні зауважень одразу. Коли інструменти
налаштовані з першого рядка, кожна помилка ловиться в момент її появи, коли її найлегше виправити.

---

### Крок 0.1 — Перевірка робочого середовища

**Що робимо:** з'ясовуємо, які інструменти вже встановлені та яких версій.

**Навіщо:** проєкт залежить від кількох зовнішніх програм. Краще одразу знати, чого бракує,
ніж отримати незрозумілу помилку посеред налаштування.

| Інструмент | Для чого потрібен у проєкті |
| :--- | :--- |
| **WSL2 (Linux)** | Робоче середовище. Matrix-інструменти, Docker і Python поводяться в Linux передбачуваніше, ніж у Windows. |
| **git** | Контроль версій. План передбачає роботу через невеликі PR, тому історія змін потрібна з першого дня. |
| **uv** | Менеджер пакетів і Python-версій. Замінює одразу `pip`, `venv`, `pyenv` і `pip-tools`, працює в десятки разів швидше й фіксує точні версії залежностей у `uv.lock`. |
| **Python 3.14** | Цільова версія мови. 💡 `uv` вміє сам завантажити потрібну версію Python, тому системний Python може бути будь-яким. |
| **Docker + Docker Compose** | Запуск локального Synapse та Element Web в ізольованих контейнерах, без встановлення їх у систему. |
| **VS Code (`code`)** | Редактор. Важливо, щоб він запускався *з WSL*, а не як звичайна Windows-програма (див. крок 0.2). |

**Як:** у терміналі WSL (Ubuntu тощо) виконати по черзі:

```bash
$ uname -a
$ git --version
$ uv --version
$ python3 --version
$ docker --version
$ docker compose version
$ code --version
```

**Очікуваний результат:** кожна команда друкує версію. Якщо якась команда видає
`command not found` — інструмент не встановлено (або він не доступний у WSL), і його треба поставити
до переходу далі.

⚠️ **Docker у WSL.** Зазвичай Docker надає Docker Desktop для Windows з увімкненою опцією
*Settings → Resources → WSL Integration* для вашого дистрибутиву. Якщо `docker --version` працює,
а `docker ps` видає помилку з'єднання — Docker Desktop не запущений або інтеграцію не ввімкнено.

---

### Крок 0.2 — VS Code: робота через WSL та розширення

**Що робимо:** відкриваємо теку проєкту у VS Code так, щоб редактор працював *усередині WSL*,
і ставимо розширення, які підсвічуватимуть ті самі помилки, що й перевірки в CI.

**Навіщо:**

- 💡 Якщо відкрити теку як Windows-шлях (`\\wsl$\...`), VS Code шукатиме Python, `uv` і `.venv`
  у Windows — і не знайде їх. Розширення **WSL** запускає «серверну частину» VS Code всередині
  Linux, тож редактор бачить те саме оточення, що й термінал.
- 💡 Розширення для `ruff` і `mypy` показують помилки прямо під час набору коду, а не лише після
  запуску команд. Це скорочує цикл «написав → дізнався про помилку» до секунд.

**Як:**

1. У терміналі WSL перейти в теку проєкту й відкрити її:

   ```bash
   $ cd ~/projects/mxflow
   $ code .
   ```

   ⚠️ Якщо в назві теки є пробіл, шлях треба брати в лапки. Цього пробілу ми позбудемося в кроці 0.3.

2. Переконатися, що в лівому нижньому куті VS Code є зелена/синя плашка **`WSL: <назва дистрибутиву>`**.

3. Встановити розширення (вкладка *Extensions*, `Ctrl+Shift+X`). Вони мають ставитися з позначкою
   **«Install in WSL»**:

   | Розширення | Ідентифікатор | Навіщо |
   | :--- | :--- | :--- |
   | WSL | `ms-vscode-remote.remote-wsl` | Робота редактора всередині Linux (ставиться на стороні Windows) |
   | Python | `ms-python.python` | Вибір інтерпретатора (`.venv`), запуск і налагодження |
   | Pylance | `ms-python.vscode-pylance` | Автодоповнення й навігація по коду |
   | Ruff | `charliermarsh.ruff` | Лінтинг і форматування за тими ж правилами, що й у CI |
   | Mypy Type Checker | `ms-python.mypy-type-checker` | Строга перевірка типів прямо в редакторі |
   | Even Better TOML | `tamasfe.even-better-toml` | Підсвічування й валідація `pyproject.toml` |
   | Container Tools / Docker | `ms-azuretools.vscode-containers` | Перегляд контейнерів Synapse/Element, логів і томів |

   💡 Те саме можна зробити з терміналу WSL — розширення одразу стануть на стороні Linux:

   ```bash
   $ code --install-extension ms-python.mypy-type-checker
   $ code --install-extension tamasfe.even-better-toml
   $ code --install-extension ms-azuretools.vscode-containers
   $ code --list-extensions
   ```

**Перевірка:** плашка `WSL: ...` у куті вікна; у списку розширень вони позначені як встановлені
в розділі **WSL: <дистрибутив> — Installed**.

---

### Крок 0.3 — Перейменування теки проєкту

**Що робимо:** перейменовуємо `~/projects/mxflow v0.1.0` → `~/projects/mxflow`.

**Навіщо:**

- 💡 **Пробіли в шляхах** — джерело дрібних, але дратівливих помилок: кожен шлях у терміналі,
  скриптах, `Makefile` чи CI доводиться брати в лапки, а деякі інструменти обробляють такі шляхи некоректно.
- 💡 **Назва пакета.** `uv init` за замовчуванням бере назву проєкту з назви теки. З теки
  `mxflow v0.1.0` вийшло б щось на кшталт `mxflow-v0-1-0` замість `mxflow`.
- 💡 **Версія не належить до назви теки.** Номер версії зберігається в `pyproject.toml` і в
  git-тегах (`v0.1.0`). Тека, названа за версією, застаріє після першого ж релізу.

**Як:**

1. Закрити VS Code і всі термінали, відкриті в цій теці (зокрема сесію Claude Code).
2. Виконати:

   ```bash
   $ cd ~/projects
   $ mv "mxflow v0.1.0" mxflow
   $ cd ~/projects/mxflow
   $ code .
   ```

⚠️ **Якщо теку скопіювали, а не перейменували**, лишаться дві копії, і рано чи пізно правки потраплять
не в ту. Спершу порівняйте їх, і лише за порожнього виводу `diff` видаляйте стару:

```bash
$ diff -r ~/projects/"mxflow v0.1.0" ~/projects/mxflow
$ rm -r ~/projects/"mxflow v0.1.0"
```

**Перевірка:** `pwd` друкує `/home/<user>/projects/mxflow`; VS Code відкрився з плашкою `WSL: ...`.

---

### Крок 0.4 — Налаштування git та доступу до GitHub

**Що робимо:** налаштовуємо особу автора комітів, гілку за замовчуванням, SSH-ключ для GitHub
і консольну утиліту `gh`.

**Навіщо:** план передбачає роботу через невеликі Pull Request'и та CI на GitHub Actions.
Для цього потрібні три речі: git має знати, *хто* робить коміти; GitHub має *довіряти* вашому
комп'ютеру без введення пароля щоразу; а `gh` дозволяє створювати репозиторії та PR прямо з терміналу.

#### 0.4.1 Особа автора комітів

```bash
$ git config --global user.name "Ваше Ім'я"
$ git config --global user.email "ID+логін@users.noreply.github.com"
```

💡 **Чому noreply-адреса.** Email автора записується в *кожен* коміт і стає публічним разом із
репозиторієм. GitHub надає приватну адресу виду `12345678+login@users.noreply.github.com`
(*Settings → Emails → Keep my email addresses private*) — коміти все одно прив'язуються до вашого
профілю, але реальна пошта не потрапляє до спам-ботів.

#### 0.4.2 Базові налаштування git

```bash
$ git config --global init.defaultBranch main
$ git config --global pull.rebase true
$ git config --global core.autocrlf input
```

| Параметр | Навіщо |
| :--- | :--- |
| `init.defaultBranch main` | Нові репозиторії стартують із гілки `main` — сучасний стандарт GitHub. |
| `pull.rebase true` | `git pull` ставить ваші локальні коміти поверх віддалених замість створення зайвих merge-комітів. Історія лишається лінійною й читабельною. |
| `core.autocrlf input` | Гарантує Unix-закінчення рядків (`LF`) у репозиторії. ⚠️ Особливо важливо у WSL, де поруч є Windows із `CRLF`. |

#### 0.4.3 SSH-ключ для GitHub

💡 **Навіщо SSH.** GitHub не приймає пароль акаунта для `git push`. Є два шляхи: токен (HTTPS) або
SSH-ключ. SSH-ключ налаштовується один раз: приватна частина лишається лише на вашому комп'ютері,
публічна — передається GitHub.

```bash
# Перевірити, чи ключ уже існує
$ ls ~/.ssh/id_ed25519.pub

# Якщо файлу немає — створити (на запит пароля до ключа бажано задати passphrase)
$ ssh-keygen -t ed25519 -C "wsl-laptop"

# Показати публічну частину
$ cat ~/.ssh/id_ed25519.pub
```

- `-t ed25519` — сучасний алгоритм: короткі ключі, висока стійкість.
- `-C` — лише мітка-коментар, щоб у списку ключів на GitHub розуміти, з якого пристрою цей ключ.

Скопіювати вивід `cat` і додати на GitHub: *Settings → SSH and GPG keys → New SSH key*
(тип — *Authentication Key*).

⚠️ Ніколи не передавати й не комітити файл **без** `.pub` — це приватний ключ.

**Перевірка:**

```bash
$ ssh -T git@github.com
# Hi <login>! You've successfully authenticated, but GitHub does not provide shell access.
```

#### 0.4.4 GitHub CLI (`gh`)

💡 `gh` дозволяє створити репозиторій, відкрити PR, переглянути статус CI та коментарі рев'ю,
не виходячи з терміналу. Це пришвидшує цикл «гілка → PR → рев'ю → merge».

Встановлення для Ubuntu/Debian — з офіційного apt-репозиторію GitHub
(джерело: <https://github.com/cli/cli/blob/trunk/docs/install_linux.md>):

```bash
# 1. Ключ, яким підписані пакети
$ sudo mkdir -p -m 755 /etc/apt/keyrings
$ wget -qO- https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null
$ sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg

# 2. Адреса репозиторію
$ echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list

# 3. Встановлення
$ sudo apt update && sudo apt install gh
```

💡 **Чому не просто `apt install gh`.** У стандартних репозиторіях Ubuntu версія `gh` значно старіша,
а `gh` залежить від API GitHub, який змінюється. Офіційний репозиторій дає актуальну версію.

```bash
$ gh auth login
# GitHub.com → SSH → обрати наявний ключ ~/.ssh/id_ed25519.pub → Login with a web browser
```

**Перевірка:**

```bash
$ gh auth status
$ git config --global --list
```


---

### Крок 0.5 — Ініціалізація проєкту через `uv`

**Що робимо:** створюємо каркас Python-пакета: `pyproject.toml`, теку `src/mxflow/` і локальний git-репозиторій.

**Навіщо:** `pyproject.toml` — єдиний файл, у якому описано проєкт: назва, версія, залежності, налаштування
`ruff`, `mypy` і `pytest`. Його читають і `uv`, і редактор, і CI, тому всі бачать однакові правила.

**Як:**

```bash
$ cd ~/projects/mxflow
$ uv init --lib --package --name mxflow --python 3.14 --description "ООП-фреймворк для Matrix-ботів на Python 3.14+"
$ uv sync
```

| Параметр | Навіщо |
| :--- | :--- |
| `--lib` | Створює бібліотеку, а не застосунок: структура `src/` і маркер `py.typed`. |
| `--package` | Проєкт збирається й встановлюється як пакет. Для `--lib` це й так типово, тут — для наочності. |
| `--name mxflow` | Явна назва, що не залежить від назви теки. |
| `--python 3.14` | Записує `requires-python = ">=3.14"` і версію в `.python-version`. |

**Що з'явилося:**

| Файл | Роль |
| :--- | :--- |
| `pyproject.toml` | Опис проєкту та його залежностей |
| `.python-version` | Версія Python, яку `uv` бере для цього проєкту |
| `src/mxflow/__init__.py` | Робить теку пакетом; усередині — функція-приклад `hello()` |
| `src/mxflow/py.typed` | Порожній маркер (PEP 561): повідомляє `mypy`, що пакет має анотації типів |
| `.gitignore` | Перелік того, що не потрапляє в git |
| `uv.lock` | Точні версії всіх залежностей. Створює `uv sync`; файл **комітимо** |
| `.venv/` | Ізольоване оточення. Створює `uv sync`; **не** комітимо |

💡 **Чому `src/`.** Якби пакет лежав у корені, `import mxflow` брав би файли просто з поточної теки,
навіть якщо пакет зібрано з помилкою. З `src/` тести працюють зі *встановленим* пакетом, як у користувача.

**Перевірка:**

```bash
$ uv run python -c "import mxflow; print(mxflow.hello())"
# Hello from mxflow!
```

---

### Крок 0.6 — `.gitignore`, перший коміт і репозиторій на GitHub

#### 0.6.1 Доповнити `.gitignore`

**Навіщо:** те, що потрапило в публічний репозиторій, слід вважати розголошеним: видалення файлу наступним
комітом не прибирає його з історії. Тому секрети ігноруємо *до* першого коміту, ще до появи самих файлів.

Додати в кінець файлу `.gitignore`:

```gitignore

# Секрети
.env

# Стан бота: ключі шифрування та бази даних
crypto_store/
*.sqlite3
*.sqlite3-*

# Кеші інструментів
.mypy_cache/
.pytest_cache/
.ruff_cache/
.coverage
```

- 💡 `.env.example` не ігнорується: шаблон `.env` збігається лише з повною назвою. Це добре, бо приклад без секретів має бути в репозиторії.
- 💡 `*.sqlite3-*` — допоміжні файли `-wal` і `-shm`, які SQLite створює у WAL-режимі. У них теж є дані.

**Перевірка** (команда друкує шляхи, які git ігноруватиме; `.env.example` у виводі бути не повинно):

```bash
$ git check-ignore .env .env.example crypto_store/ bot.sqlite3 bot.sqlite3-wal .venv
```

#### 0.6.2 Перший коміт

```bash
$ git config --global core.quotePath false
$ git add .
$ git status
$ git commit -m "chore: ініціалізувати проєкт mxflow"
```

- 💡 `core.quotePath false` — щоб git показував кириличні назви файлів як є, а не кодами `\320\277...`.
- 💡 `git add` кладе зміни в *індекс* — чернетку майбутнього коміту. `git status` перед комітом — звичка,
  яка рятує від випадково доданих файлів: переглянути список і переконатися, що там немає `.venv` чи `.env`.
- 💡 Префікс `chore:` — угода Conventional Commits: `feat` — нова функція, `fix` — виправлення,
  `docs` — документація, `test` — тести, `chore` — обслуговування. З такої історії легше скласти changelog.

#### 0.6.3 Репозиторій на GitHub

```bash
$ gh repo create mxflow --public --source=. --remote=origin --push --description "ООП-фреймворк для Matrix-ботів на Python 3.14+"
```

| Параметр | Навіщо |
| :--- | :--- |
| `--public` | Публічний репозиторій |
| `--source=.` | Узяти наявний локальний репозиторій з поточної теки |
| `--remote=origin` | Зберегти адресу GitHub під стандартною назвою `origin` |
| `--push` | Одразу надіслати коміти |

**Перевірка:**

```bash
$ git status                 # гілка main відповідає origin/main, змін немає
$ git log --format='%h %an <%ae> %s'   # email має бути noreply
$ gh repo view --web         # відкрити сторінку репозиторію
```

⚠️ **`gh repo view --web` у WSL** може видати `exec: "xdg-open,...": executable file not found`: у Linux-частині
немає браузера. На репозиторій це не впливає. Адресу з рядка `Opening https://...` можна відкрити через `Ctrl+клік`.

---

### Крок 0.7 — Залежності, `ruff`, `mypy`, `pytest` і перший Pull Request

**Що робимо:** додаємо залежності, вмикаємо перевірки якості й проводимо зміни через PR.

#### 0.7.1 Гілка

```bash
$ git switch -c chore/tooling
```

💡 **Навіщо гілка.** `main` має завжди бути робочою. Зміни готуємо окремо, переглядаємо в PR і лише тоді зливаємо.
Незакомічені правки `git switch -c` переносить у нову гілку разом із вами.

#### 0.7.2 Залежності

```bash
$ uv add "matrix-nio[e2e]>=0.26.0" "vodozemac>=0.10.0" "markdown-it-py>=4.4.0" "aiosqlite>=0.22.1"
$ uv add --optional pydantic "pydantic>=2.14" "pydantic-settings>=2.16"
$ uv add --dev ruff mypy pytest "pytest-asyncio>=1.5.0" pytest-cov
$ uv sync --all-extras
```

| Група | Хто її отримує |
| :--- | :--- |
| `dependencies` | Кожен, хто встановить `mxflow` |
| `optional-dependencies` (екстра) | Лише той, хто попросить: `mxflow[pydantic]` |
| `dependency-groups.dev` | Лише розробники `mxflow`; у зібраний пакет не потрапляє |

#### 0.7.3 Налаштування інструментів

Додати в кінець `pyproject.toml`:

```toml

[tool.ruff]
target-version = "py314"
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "ANN", "ASYNC", "SIM", "RUF"]
ignore = ["RUF001", "RUF002", "RUF003"]

[tool.mypy]
python_version = "3.14"
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["--strict-markers", "--strict-config"]
asyncio_mode = "auto"
markers = ["integration: тести, яким потрібен запущений Synapse"]
```

- `select` — набори правил: `E`/`W`/`F` — стиль і явні помилки, `I` — порядок імпортів, `UP` — сучасний синтаксис,
  `B` — типові баги, `ANN` — обов'язкові анотації (зокрема заборона `Any`), `ASYNC` — помилки в асинхронному коді,
  `SIM` — спрощення, `RUF` — власні правила Ruff.
- `ignore = ["RUF001", ...]` — ці правила скаржаться на літери, схожі на латинські («а», «о», «і»), тобто на звичайний український текст.
- `strict = true` — `mypy` вимагає типів усюди. На порожньому проєкті це нічого не коштує, а ввімкнути пізніше — дорого.
- `asyncio_mode = "auto"` — асинхронні тести запускаються без декоратора на кожному.
- `--strict-markers` — друкарська помилка в назві маркера стає помилкою, а не тихо ігнорується.

#### 0.7.4 Перший код і тест

`src/mxflow/__init__.py` (замінити вміст повністю):

```python
# src/mxflow/__init__.py
"""mxflow — ООП-фреймворк для розробки Matrix-ботів."""

from importlib.metadata import version

__version__ = version("mxflow")
```

`tests/unit/test_package.py` (новий файл):

```python
# tests/unit/test_package.py
"""Перевірки, що пакет встановлено й він імпортується."""

import mxflow


def test_version_is_available() -> None:
    """Пакет повідомляє свою версію з метаданих."""
    assert mxflow.__version__ == "0.1.0"
```

💡 Версія читається з метаданих пакета, тож живе в одному місці — у `pyproject.toml`.

#### 0.7.5 Чотири перевірки

```bash
$ uv run ruff check .
$ uv run ruff format --check .
$ uv run mypy src tests
$ uv run pytest -m "not integration"
```

Якщо `format --check` скаржиться, виправляє `uv run ruff format .`; багато зауважень `check` — `uv run ruff check --fix .`.

#### 0.7.6 Коміт і Pull Request

```bash
$ git add .
$ git status
$ git commit -m "chore: додати залежності та налаштувати ruff, mypy і pytest"
$ git push -u origin chore/tooling
$ gh pr create --base main --title "chore: залежності та інструменти якості" --body "Етап 0: залежності, ruff, mypy --strict, pytest і перший тест."
```

💡 `-u` пов'язує локальну гілку з віддаленою: далі досить просто `git push`.

#### 0.7.7 Що таке Pull Request, рев'ю та злиття

**PR (Pull Request)** — «запит на втягування»: ви просите власника гілки `main` *втягнути* (pull) зміни з вашої гілки.
У GitLab те саме називається **MR (Merge Request)**, «запит на злиття».

PR — це не копія коду, а порівняння двох гілок. Тому новий `git push` у ту саму гілку оновлює відкритий PR автоматично,
і створювати новий після виправлень не треба.

| Вкладка на GitHub | Що там |
| :--- | :--- |
| *Conversation* | Опис, обговорення, кнопка Merge |
| *Commits* | Коміти гілки |
| *Checks* | Результати CI |
| *Files changed* | Різниця: зелене додано, червоне видалено. Тут роблять рев'ю |

**Виправлення після рев'ю** — звичайний коміт у ту саму гілку. Приклад: тест опинився в `tests/` замість `tests/unit/`:

```bash
$ mkdir -p tests/unit
$ git mv tests/test_package.py tests/unit/test_package.py
$ uv run pytest -m "not integration"
$ git add .
$ git commit -m "test: перенести test_package.py до tests/unit"
$ git push
```

💡 `git mv` переміщує файл і одразу додає це переміщення в індекс.

**Злиття:**

```bash
$ gh pr merge --squash --delete-branch
$ git switch main
$ git pull
```

💡 `--squash` склеює всі коміти гілки в один: у `main` одна задача дорівнює одному коміту, без проміжних виправлень.
`--delete-branch` прибирає вже непотрібну гілку локально й на GitHub.

---

### Крок 0.8 — CI: автоматичні перевірки на GitHub Actions

**CI (Continuous Integration)** — безперервна інтеграція: GitHub на чистій машині сам запускає перевірки для кожного PR.

**Навіщо:** локально легко забути запустити `mypy` або не закомітити файл, без якого в інших нічого не працює.
CI бере лише те, що є в репозиторії, тому такі помилки видно до злиття.

#### 0.8.1 Гілка й файл

```bash
$ git switch -c ci/github-actions
$ mkdir -p .github/workflows
```

`.github/workflows/ci.yml`:

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  checks:
    name: Python ${{ matrix.python }}
    runs-on: ubuntu-latest
    timeout-minutes: 10
    continue-on-error: ${{ matrix.experimental }}
    strategy:
      fail-fast: false
      matrix:
        include:
          - python: "3.14"
            experimental: false
          - python: "3.15"
            experimental: true
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python }}
      - run: uv sync --locked --all-extras
      - run: uv run --no-sync ruff check .
      - run: uv run --no-sync ruff format --check .
      - run: uv run --no-sync mypy src tests
      - run: uv run --no-sync pytest -m "not integration"
```

| Рядок | Навіщо |
| :--- | :--- |
| `on` | Запуск для кожного PR і після злиття в `main` |
| `permissions: contents: read` | CI може лише читати код: мінімум прав |
| `matrix` | Ті самі кроки на двох версіях Python паралельно |
| `continue-on-error` | Збій на експериментальній 3.15 не робить увесь запуск червоним |
| `fail-fast: false` | Збій на одній версії не скасовує іншу |
| `timeout-minutes: 10` | Завислий тест не триматиме машину годинами |
| `--locked` | Помилка, якщо `uv.lock` не відповідає `pyproject.toml` |
| `--no-sync` | Оточення вже готове, повторно його не перевіряти |

⚠️ У YAML відступи — це структура. Лише пробіли, жодних табуляцій.

⚠️ `"3.14"` пишемо в лапках: без них YAML читає версію як число, і `3.20` перетворилося б на `3.2`.

**Як читати цей файл.** GitHub шукає інструкції саме в теці `.github/workflows/`. Структура вкладена:

- **workflow** — увесь файл; `on` каже, коли його запускати;
- **job** (`checks`) — завдання на окремій чистій віртуальній машині; `matrix` створює дві його копії;
- **step** — крок усередині job; кроки йдуть по черзі, і після першої помилки решта не виконується.

Крок буває двох видів: `uses` запускає готову дію з GitHub, `run` — звичайну команду термінала.

У YAML `ключ: значення` — це словник, а рядок із `- ` — елемент списку. Вкладеність задають відступи по 2 пробіли.
`${{ matrix.python }}` — підстановка: GitHub замінить її на `3.14` або `3.15`.

#### 0.8.2 Прибрати попередження pytest-asyncio

У `pyproject.toml` після `asyncio_mode = "auto"` додати:

```toml
asyncio_default_fixture_loop_scope = "function"
```

**Що це означає.** Асинхронний код виконує **цикл подій** (event loop). **Фікстура** — функція, що готує дані для тесту,
наприклад підключення до бази. Налаштування визначає, у якому циклі працюють асинхронні фікстури:
`"function"` — в окремому циклі для кожного тесту, тож тести не впливають один на одного.

Без цього рядка `pytest-asyncio` сам обирає поведінку й попереджає, що в майбутній версії вона зміниться.
Ми фіксуємо її явно. Порядок рядків усередині секції `[tool.pytest.ini_options]` не важливий, важлива сама секція.

#### 0.8.3 PR і перевірка

```bash
$ git add .
$ git status
$ git commit -m "ci: додати перевірки на GitHub Actions"
$ git push -u origin ci/github-actions
$ gh pr create --base main --title "ci: перевірки на GitHub Actions" --body "ruff, mypy і pytest на Python 3.14 та експериментально на 3.15."
$ gh pr checks --watch
```

Якщо перевірка червона: `gh run view --log-failed` покаже лог кроку, що впав.

**Що робить кожна команда.** Зміни проходять чотири місця:
робоча тека → індекс (`git add`) → локальна історія (`git commit`) → GitHub (`git push`).

| Команда | Дія |
| :--- | :--- |
| `git add .` | Додає в індекс (список змін для наступного коміту) усі зміни з поточної теки `.`, крім файлів із `.gitignore` |
| `git status` | Нічого не змінює, лише показує гілку й файли в індексі. Остання нагода помітити зайве |
| `git commit -m "..."` | Зберігає індекс як коміт у локальній історії; `-m` (message) — його опис |
| `git push -u origin ci/github-actions` | Надсилає коміти гілки на GitHub. `origin` — назва віддаленого репозиторію, `-u` запам'ятовує зв'язок гілок |
| `gh pr create ...` | Створює PR: `--base` — куди зливати, `--title` — заголовок, `--body` — опис. Звідки зливати — поточна гілка |
| `gh pr checks --watch` | Показує перевірки PR; `--watch` оновлює їх, доки всі не завершаться |

💡 Префікс `ci:` — тип зміни за угодою Conventional Commits. Інші типи: `feat` (нова можливість), `fix` (виправлення),
`docs` (документація), `test` (тести), `chore` (обслуговування).

#### 0.8.4 Доповнити PR і злити

```bash
$ git add .
$ git commit -m "docs: пояснити команди git і gh"
$ git push
$ gh pr checks --watch
$ gh pr merge --squash --delete-branch
$ git switch main
$ git pull
```

Новий PR не потрібен: `git push` доповнює відкритий, і CI запускається знову.

---

### Крок 0.9 — Захист гілки `main`

**Навіщо:** зараз CI лише повідомляє про помилки, але не заважає злити червоний PR чи зробити `git push` просто в `main`.
**Ruleset** (набір правил) на GitHub це забороняє, тож у `main` завжди перевірений код.

#### 0.9.1 Створити правила

Це одна довга команда для **термінала**, файл створювати не треба. Скопіюйте весь блок від `gh api` до останнього `JSON`,
вставте (`Ctrl+Shift+V`) і натисніть Enter. Замість `<login>` підставте свій логін GitHub.
Успіх — відповідь, у якій є `"name": "protect-main"`. Те саме можна налаштувати на сайті: *Settings → Rules → Rulesets*.

```bash
$ gh api --method POST repos/<login>/mxflow/rulesets --input - <<'JSON'
{
  "name": "protect-main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "dismiss_stale_reviews_on_push": false,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false,
        "allowed_merge_methods": ["squash"]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": false,
        "required_status_checks": [{ "context": "Python 3.14" }]
      }
    }
  ]
}
JSON
```

| Частина | Навіщо |
| :--- | :--- |
| `gh api --method POST` | Надсилає запит до GitHub API; `POST` означає «створити» |
| `--input - <<'JSON' ... JSON` | Тіло запиту — текст між двома мітками `JSON` |
| `enforcement: active` | Правила діють одразу |
| `~DEFAULT_BRANCH` | Правила стосуються головної гілки, тобто `main` |
| `deletion` | Забороняє видалити гілку |
| `non_fast_forward` | Забороняє `git push --force`, який переписує історію |
| `pull_request` | Зміни лише через PR, злиття лише через squash |
| `required_approving_review_count: 0` | Схвалення не потрібне: власний PR схвалити не можна, а працюємо самі |
| `required_status_checks` | Без зеленої перевірки `Python 3.14` злити не можна. 3.15 експериментальна, тому її не вимагаємо |

⚠️ `Python 3.14` — це назва job із `ci.yml`. Якщо її змінити там, треба змінити й у правилах, інакше PR чекатимуть вічно.

#### 0.9.2 Перевірити, що захист працює

```bash
$ git commit --allow-empty -m "test: перевірка захисту main"
$ git push
$ git reset --soft HEAD~1
```

`git push` **має** завершитися помилкою `GH013: Repository rule violations found`. Остання команда прибирає тестовий коміт.

⚠️ Саме `--soft`: він скасовує коміт, але не чіпає файли. `--hard` стер би всі незакомічені зміни.

#### 0.9.3 Зберегти зміни через PR

```bash
$ git switch -c docs/branch-protection
$ git add .
$ git commit -m "docs: описати захист гілки main"
$ git push -u origin docs/branch-protection
$ gh pr create --base main --title "docs: захист гілки main" --body "Крок 0.9 самовчителя."
$ gh pr checks --watch
$ gh pr merge --squash --delete-branch
```

---

### Крок 0.10 — Тестовий сервер: Synapse та Element Web у Docker

**Навіщо:** боту потрібен Matrix-сервер. На власному можна безпечно експериментувати, без інтернету й чужих кімнат.

- **Synapse** — сервер Matrix: зберігає користувачів, кімнати й повідомлення.
- **Element Web** — чат у браузері, через який ми писатимемо боту.
- **Docker** запускає програму в ізольованому контейнері; **Docker Compose** описує кілька контейнерів в одному файлі.

#### 0.10.1 Звільнити порт і створити гілку (термінал)

Порт 8008 може використовувати лише одна програма. Якщо там уже працює інший контейнер `synapse`, зупиніть його:

```bash
$ docker stop synapse
$ git switch -c chore/docker-stand
$ mkdir -p docker
```

💡 `docker stop` нічого не видаляє. Повернути контейнер: `docker start synapse` (коли порт вільний).

#### 0.10.2 Файл `docker/docker-compose.yml` (VS Code)

```yaml
name: mxflow

services:
  synapse:
    image: matrixdotorg/synapse:v1.167.1
    restart: unless-stopped
    environment:
      SYNAPSE_SERVER_NAME: localhost
      SYNAPSE_REPORT_STATS: "no"
    ports:
      - "127.0.0.1:8008:8008"
    volumes:
      - synapse-data:/data
    healthcheck:
      test: ["CMD", "curl", "-fsS", "http://localhost:8008/health"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s

  element:
    image: vectorim/element-web:v1.12.38
    restart: unless-stopped
    ports:
      - "127.0.0.1:8080:80"
    volumes:
      - ./element-config.json:/app/config.json:ro
    depends_on:
      synapse:
        condition: service_healthy

volumes:
  synapse-data:
```

| Рядок | Навіщо |
| :--- | :--- |
| `name: mxflow` | Назва проєкту Compose, префікс для контейнерів і томів |
| `image: ...:v1.167.1` | Точна версія образу. З `latest` стенд міг би несподівано змінитися |
| `SYNAPSE_SERVER_NAME` | Ім'я сервера: адреси матимуть вигляд `@bot:localhost` |
| `SYNAPSE_REPORT_STATS: "no"` | Не надсилати статистику розробникам Synapse |
| `127.0.0.1:8008:8008` | Порт комп'ютера → порт контейнера. `127.0.0.1` закриває доступ з інших пристроїв |
| `synapse-data:/data` | Named volume: дані зберігаються окремо й переживають видалення контейнера |
| `healthcheck` | Кожні 10 с перевіряє, чи сервер справді відповідає |
| `./element-config.json:...:ro` | Підставляє наш файл у контейнер лише для читання (read-only) |
| `depends_on` | Element стартує, коли Synapse готовий |

#### 0.10.3 Файл `docker/element-config.json` (VS Code)

```json
{
  "default_server_config": {
    "m.homeserver": {
      "base_url": "http://localhost:8008",
      "server_name": "localhost"
    }
  }
}
```

Каже Element, до якого сервера підключатися. Адреса — `localhost`, бо запити надсилає ваш браузер, а не контейнер.

#### 0.10.4 Запуск (термінал)

```bash
$ docker compose -f docker/docker-compose.yml run --rm synapse generate
$ docker compose -f docker/docker-compose.yml up -d --wait
$ docker compose -f docker/docker-compose.yml ps
```

| Команда | Дія |
| :--- | :--- |
| `run --rm synapse generate` | Один раз створює налаштування й ключі сервера. `--rm` прибирає тимчасовий контейнер |
| `up -d --wait` | Запускає обидва контейнери у фоні й чекає, доки вони стануть `healthy` |
| `ps` | Показує стан контейнерів |

⚠️ Згенерований `homeserver.yaml` містить секрети. Він лежить у volume, а не в репозиторії, тому в git не потрапить.

⚠️ `docker compose ... down` видаляє контейнери, але лишає дані. `down -v` видаляє **і дані**.

#### 0.10.5 Користувачі (термінал)

Команду виконати двічі: для себе (`viktor`) і для бота (`mxbot`):

```bash
$ docker compose -f docker/docker-compose.yml exec synapse register_new_matrix_user -c /data/homeserver.yaml http://localhost:8008
```

Вона запитає ім'я, пароль двічі (під час введення його не видно) і `Make admin`: відповідь `no`.

Перевірка: відкрити <http://localhost:8080> і увійти як `viktor`.

---

### Крок 0.11 — Токен бота, `.env` і `.env.example`

**Навіщо:** бот має входити на сервер без пароля в коді. Під час входу сервер видає:

- **`access_token`** — тимчасова заміна пароля: хто його має, той діє від імені бота;
- **`device_id`** — номер пристрою. До нього прив'язані ключі шифрування, тому він має бути **постійним**.

Отже, входимо з паролем один раз, а далі використовуємо збережену пару. Новий вхід створив би новий пристрій без старих ключів.

#### 0.11.1 Зберегти стенд у коміт (термінал)

```bash
$ git add .
$ git commit -m "chore: додати Docker-стенд із Synapse та Element Web"
```

#### 0.11.2 Отримати токен (термінал)

Вставити весь блок до останнього `PY` і ввести пароль `mxbot` (його не буде видно):

```bash
uv run python - <<'PY'
import json
import os
from getpass import getpass
from urllib.request import Request, urlopen

HOMESERVER = "http://localhost:8008"
body = {
    "type": "m.login.password",
    "identifier": {"type": "m.id.user", "user": "mxbot"},
    "password": getpass("Пароль mxbot: "),
    "initial_device_display_name": "mxflow bot",
}
request = Request(
    f"{HOMESERVER}/_matrix/client/v3/login",
    data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"},
)
with urlopen(request) as response:
    login = json.load(response)

fd = os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with open(fd, "w", encoding="utf-8") as env:
    env.write(f"MXFLOW_HOMESERVER={HOMESERVER}\n")
    env.write(f"MXFLOW_USER_ID={login['user_id']}\n")
    env.write(f"MXFLOW_DEVICE_ID={login['device_id']}\n")
    env.write(f"MXFLOW_ACCESS_TOKEN={login['access_token']}\n")
print("Готово: .env створено для", login["user_id"])
PY
```

| Частина | Навіщо |
| :--- | :--- |
| `python - <<'PY' ... PY` | Виконує текст між мітками як програму, без окремого файлу |
| `getpass` | Запитує пароль, не показуючи його й не лишаючи в історії термінала |
| `Request`, `urlopen` | Надсилає запит на вхід до Matrix API |
| `O_EXCL` | Не перезаписує наявний `.env`: випадковий повтор не знищить токен |
| `0o600` | Читати файл може лише його власник |

`HTTP Error 403` означає неправильний пароль. `FileExistsError` — `.env` уже існує.

#### 0.11.3 Перевірити токен (термінал)

```bash
(set -a; . ./.env; curl -sS -H "Authorization: Bearer $MXFLOW_ACCESS_TOKEN" "$MXFLOW_HOMESERVER/_matrix/client/v3/account/whoami"); echo
```

Запит `whoami` питає сервер: «хто я з цим токеном?». У відповіді має бути `@mxbot:localhost`. Дужки `( )` обмежують дію змінних
однією командою.

#### 0.11.4 Файл `.env.example` (VS Code)

У корені проєкту, поруч із `pyproject.toml`:

```bash
# Скопіюйте у .env і підставте свої значення. Файл .env ніколи не комітити!
MXFLOW_HOMESERVER=http://localhost:8008
MXFLOW_USER_ID=@mxbot:localhost
MXFLOW_DEVICE_ID=
MXFLOW_ACCESS_TOKEN=
```

💡 `.env` містить секрети й лишається на комп'ютері. `.env.example` — порожній зразок для git: показує, які змінні потрібні.

#### 0.11.5 Перевірка й PR (термінал)

```bash
$ git check-ignore .env
$ git status
```

Перша команда має вивести `.env` (файл ігнорується), а в `git status` його **не** має бути.

```bash
$ git add .
$ git commit -m "docs: додати .env.example і описати стенд"
$ git push -u origin chore/docker-stand
$ gh pr create --base main --title "chore: Docker-стенд і зразок .env" --body "Synapse, Element Web і .env.example для локальної розробки."
$ gh pr checks --watch
$ gh pr merge --squash --delete-branch
```
