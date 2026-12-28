<!-- fmt: off -->
# Робота над `mxflow` на другому комп'ютері: від WSL до першого коміту

Інструкція для чистого комп'ютера з Windows. Наприкінці матимете той самий проєкт, ті самі інструменти й зможете
продовжити з того місця, де зупинилися.

**Як це працює.** Код живе на GitHub. Кожен комп'ютер має власну копію: перед роботою ви забираєте свіжі зміни
(`git pull`), після роботи віддаєте свої (`git push`). Папку проєкту на флешці носити не треба.

**Де виконувати команди:**

- **PowerShell** — термінал Windows;
- **Ubuntu** — термінал Linux усередині WSL. Відкривається з меню «Пуск» → *Ubuntu*.

Біля кожного блоку сказано, який термінал потрібен. Копіюйте команди без змін, крім місць, де просять підставити своє.

| Частина | Що робимо | Обов'язково зараз? |
| :--- | :--- | :--- |
| 0 | Надсилаємо роботу з першого комп'ютера | так |
| 1–2 | WSL, Ubuntu, базові програми | так |
| 3 | git і GitHub | так |
| 4 | Проєкт, Python, перевірки | так |
| 5 | VS Code | так |
| 6 | Claude Code та його пам'ять | якщо користуєтеся |
| 7–8 | Docker, Synapse, токен бота | ні, лише коли знадобиться запущений сервер |
| 9 | Щоденна робота на двох комп'ютерах | прочитати обов'язково |

---

## Частина 0. На першому комп'ютері, перед виходом

### 0.1 Надіслати гілку (Ubuntu)

```bash
cd ~/projects/mxflow
git status
```

Якщо у відповіді є `nothing to commit, working tree clean`, усе збережено. Якщо там перелічено файли, збережіть їх:

```bash
git add -A
git commit -m "wip: незавершена робота"
```

Тепер надсилаємо гілку:

```bash
git push -u origin feat/core-routing
```

`-u` запам'ятовує зв'язок між вашою гілкою і гілкою на GitHub, тому далі досить просто `git push`.

**Перевірка:** `git status -sb` показує `## feat/core-routing...origin/feat/core-routing` без слова `ahead`.

⚠️ Поки гілку не надіслано, вона існує лише на цьому комп'ютері. Удома її не буде.

### 0.2 Скопіювати пам'ять Claude Code (Ubuntu, за бажанням)

Claude зберігає нотатки про проєкт поза репозиторієм, тому git їх не перенесе. Складаємо їх в архів:

```bash
tar -czf ~/mxflow-memory.tar.gz -C ~/.claude/projects/-home-viktor-projects-mxflow memory
explorer.exe "$(wslpath -w ~)"
```

Друга команда відкриє домашню теку Linux у Провіднику. Скопіюйте звідти `mxflow-memory.tar.gz` на флешку.

⚠️ Не копіюйте всю теку `~/.claude`: там дані входу. Не копіюйте й файл `.env` проєкту, чому саме, сказано в частині 8.

---

## Частина 1. WSL та Ubuntu

**WSL** (Windows Subsystem for Linux) запускає справжній Linux усередині Windows. Наш проєкт розроблено в Ubuntu,
тому вдома потрібна така сама система.

### 1.1 Перевірити Windows

Натисніть `Win+R`, введіть `winver`, натисніть Enter. Потрібна Windows 11 або Windows 10 версії 2004 (збірка 19041) чи
новіша. Якщо версія старіша, спершу оновіть Windows.

### 1.2 Встановити WSL (PowerShell від імені адміністратора)

Меню «Пуск» → введіть `PowerShell` → правою кнопкою → **Запуск від імені адміністратора**.

Дивимося, які дистрибутиви доступні:

```powershell
wsl --list --online
```

Знайдіть у стовпці `NAME` рядок `Ubuntu-26.04` і встановіть його:

```powershell
wsl --install -d Ubuntu-26.04
```

Якщо назва у списку трохи інша, підставте її. **Перезавантажте комп'ютер**, коли програма про це попросить.

### 1.3 Створити користувача Linux

Після перезавантаження відкрийте Ubuntu з меню «Пуск». Перший запуск триває кілька хвилин, потім програма запитає:

1. **Ім'я користувача.** Введіть `viktor`, як на першому комп'ютері. Тоді шляхи збігатимуться, і пам'ять Claude стане
   на місце без змін.
2. **Пароль**, двічі. Символи на екрані не з'являються, це нормально. Запам'ятайте його: він потрібен для `sudo`.

### 1.4 Перевірити

У **PowerShell**:

```powershell
wsl --list --verbose
```

Біля Ubuntu у стовпці `VERSION` має бути `2`. Якщо там `1`, виконайте `wsl --set-version Ubuntu-26.04 2`.

В **Ubuntu**:

```bash
ps -p 1 -o comm=
```

Має бути `systemd`: це служба, яка запускатиме Docker. Якщо там `init`, увімкніть її:

```bash
printf '[boot]\nsystemd=true\n' | sudo tee -a /etc/wsl.conf
```

Потім у PowerShell виконайте `wsl --shutdown` і знову відкрийте Ubuntu.

### Якщо не вийшло

- **Встановлення зависло на `0.0%`**: `wsl --install --web-download -d Ubuntu-26.04`.
- **Помилка `0x80370102` або згадка про віртуалізацію**: вона вимкнена в BIOS/UEFI. Перезавантажте комп'ютер, зайдіть
  у BIOS (часто `Del` або `F2`) і увімкніть *Intel VT-x* / *Virtualization Technology* чи *AMD SVM Mode*.
- **`wsl --install` показує лише довідку**: WSL уже є. Використайте повну команду з `-d Ubuntu-26.04`.

---

## Частина 2. Базові програми (Ubuntu)

### 2.1 Оновити систему

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl wget ca-certificates
```

`apt` — встановлювач програм Ubuntu. `sudo` виконує команду з правами адміністратора й запитає пароль із кроку 1.3.

### 2.2 Встановити `uv`

`uv` керує Python і залежностями проєкту. Окремо встановлювати Python не треба: `uv` сам завантажить потрібну версію.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Закрийте термінал Ubuntu, відкрийте знову й перевірте:

```bash
uv --version
```

Потрібна версія `0.14.0` або новіша. Якщо бачите `command not found`, термінал не було перезапущено.

---

## Частина 3. git і GitHub (Ubuntu)

### 3.1 Налаштувати git

Ті самі значення, що й на першому комп'ютері:

```bash
git config --global user.name "Viktor"
git config --global user.email "213172589+PythonForViktor@users.noreply.github.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input
git config --global core.quotepath false
git config --global pull.rebase true
```

Перші два рядки підписують коміти. Решта пояснена в самовчителі, крок 0.4.2.

### 3.2 Встановити GitHub CLI

Беремо `gh` з офіційного сховища GitHub: додаємо ключ, адресу сховища, потім встановлюємо.

```bash
sudo mkdir -p -m 755 /etc/apt/keyrings
wget -qO- https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null
sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list
sudo apt update && sudo apt install -y gh
```

### 3.3 Увійти та створити SSH-ключ

```bash
gh auth login
```

Відповідайте так:

| Запитання | Відповідь |
| :--- | :--- |
| Where do you use GitHub? | `GitHub.com` |
| Preferred protocol for Git operations? | `SSH` |
| Generate a new SSH key? | `Yes` |
| Passphrase | пароль для ключа або Enter, щоб лишити без пароля |
| Title for your SSH key | `home-pc` |
| How would you like to authenticate? | `Login with a web browser` |

Програма покаже код. Відкрийте <https://github.com/login/device>, увійдіть як `PythonForViktor` і введіть його. `gh` сам
додасть публічний ключ на GitHub.

💡 Ключ із першого комп'ютера не копіюйте. У кожного комп'ютера має бути свій: загублений можна вимкнути окремо.

### 3.4 Перевірити

```bash
ssh -T git@github.com
```

На перше запитання про довіру звірте відбиток зі
[сторінкою GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)
і введіть `yes`. Успіх:

```text
Hi PythonForViktor! You've successfully authenticated, but GitHub does not provide shell access.
```

⚠️ Якщо команда зависає або пише `Connection timed out`, мережа блокує порт 22. Перейдіть на порт 443:

```bash
cat >> ~/.ssh/config <<'CONF'
Host github.com
  HostName ssh.github.com
  Port 443
  User git
CONF
chmod 600 ~/.ssh/config
```

---

## Частина 4. Проєкт (Ubuntu)

### 4.1 Завантажити

```bash
mkdir -p ~/projects
cd ~/projects
git clone git@github.com:PythonForViktor/mxflow.git
cd mxflow
git switch feat/core-routing
```

`clone` завантажує репозиторій з усією історією, `switch` переходить на робочу гілку.

⚠️ Тримайте проєкт саме в `~/projects`, а не в `/mnt/c/...`. На диску Windows файли з Linux читаються значно повільніше.

Якщо `switch` пише `invalid reference`, гілку не надіслано з першого комп'ютера: поверніться до кроку 0.1.

### 4.2 Встановити залежності

```bash
uv sync --locked --all-extras
```

`uv` прочитає `.python-version`, за потреби завантажить Python 3.14, створить `.venv` і поставить точно ті версії, що
записані в `uv.lock`.

### 4.3 Перевірити

Ті самі перевірки, що виконує CI:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
uv run pytest
```

Усі мають завершитися без помилок. Після кроку 1.3 самовчителя `pytest` показує `13 passed`; з новими кроками тестів більшає.

🎉 Від цього місця вже можна писати код.

---

## Частина 5. VS Code

Редактор ставимо у **Windows**, а працює він із файлами в **Linux**.

### 5.1 Встановити (звичайний PowerShell, не від адміністратора)

```powershell
winget install -e --id Microsoft.VisualStudioCode
```

Або завантажте з <https://code.visualstudio.com>. Закрийте PowerShell, відкрийте новий і додайте розширення WSL:

```powershell
code --install-extension ms-vscode-remote.remote-wsl
```

### 5.2 Відкрити проєкт (Ubuntu)

Перезапустіть термінал Ubuntu, щоб він побачив команду `code`, і виконайте:

```bash
cd ~/projects/mxflow
code .
```

**Перевірка:** у лівому нижньому куті вікна написано `WSL: Ubuntu-26.04`.

### 5.3 Розширення (Ubuntu)

```bash
code --install-extension ms-python.python
code --install-extension ms-python.vscode-pylance
code --install-extension charliermarsh.ruff
code --install-extension ms-python.mypy-type-checker
code --install-extension tamasfe.even-better-toml
code --install-extension ms-azuretools.vscode-containers
```

### 5.4 Вибрати Python

У VS Code натисніть `Ctrl+Shift+P`, введіть `Python: Select Interpreter` і виберіть той, що має шлях `./.venv/bin/python`.

---

## Частина 6. Claude Code (Ubuntu)

### 6.1 Встановити

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Перезапустіть термінал і перевірте: `claude --version`. Виконуйте це саме в Ubuntu, а не в PowerShell.

### 6.2 Перенести пам'ять

Відкрийте домашню теку Linux у Провіднику й покладіть туди `mxflow-memory.tar.gz` з флешки:

```bash
explorer.exe "$(wslpath -w ~)"
```

Розпакуйте:

```bash
mkdir -p ~/.claude/projects/-home-viktor-projects-mxflow
tar -xzf ~/mxflow-memory.tar.gz -C ~/.claude/projects/-home-viktor-projects-mxflow
ls ~/.claude/projects/-home-viktor-projects-mxflow/memory
```

Має з'явитися `MEMORY.md` та інші файли.

⚠️ Назва теки — це шлях до проєкту, де `/` замінено на `-`. Якщо ім'я користувача не `viktor`, змініть її відповідно.

### 6.3 Запустити

```bash
cd ~/projects/mxflow
claude
```

Під час першого запуску увійдіть у свій акаунт. Для перевірки запитайте: «На якому кроці ми зупинилися?»

💡 Пам'ять на двох комп'ютерах не синхронізується сама. Після великих кроків повторюйте копіювання.

---

## Частина 7. Docker і тестовий сервер (Ubuntu)

Для кроку 1.2 це не потрібно. Поверніться сюди, коли знадобиться запущений Synapse.

### 7.1 Встановити Docker Engine

Docker Desktop не потрібен. Додаємо офіційне сховище:

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null <<REPO
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
REPO
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Дозволяємо своєму користувачу працювати з Docker без `sudo`:

```bash
sudo usermod -aG docker "$USER"
```

⚠️ Ця група фактично дає права адміністратора в Ubuntu. Для власного комп'ютера це звична практика.

Щоб зміна діяла, у **PowerShell** виконайте `wsl --shutdown`, відкрийте Ubuntu знову й перевірте:

```bash
docker run --rm hello-world
docker compose version
```

### 7.2 Створити й запустити стенд

```bash
cd ~/projects/mxflow
docker compose -f docker/docker-compose.yml run --rm synapse generate
docker compose -f docker/docker-compose.yml up -d --wait
docker compose -f docker/docker-compose.yml ps
```

`generate` створює налаштування сервера, його виконують **один раз**. Біля `synapse` має бути `healthy`.

### 7.3 Створити користувачів

Виконайте команду двічі: для `viktor` і для `mxbot`. На `Make admin` відповідайте `no`.

```bash
docker compose -f docker/docker-compose.yml exec synapse register_new_matrix_user -c /data/homeserver.yaml http://localhost:8008
```

**Перевірка:** відкрийте <http://localhost:8080> і увійдіть як `viktor`.

💡 Це новий порожній сервер. Кімнат і повідомлень із першого комп'ютера тут немає, і для розробки вони не потрібні.

⚠️ Щодня використовуйте `stop` і `start`. Команда `down -v` видалить сервер разом із користувачами й токеном.

---

## Частина 8. Токен бота і `.env` (Ubuntu)

**Чому не скопіювати `.env` з першого комп'ютера?** Токен у ньому виданий іншим сервером, тут він не діятиме. До того ж
до `device_id` прив'язані ключі шифрування, тому кожному комп'ютеру потрібен власний пристрій.

Стенд має бути запущений. Вставте весь блок до останнього `PY` і введіть пароль `mxbot`:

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

Перевіряємо:

```bash
(set -a; . ./.env; curl -sS -H "Authorization: Bearer $MXFLOW_ACCESS_TOKEN" "$MXFLOW_HOMESERVER/_matrix/client/v3/account/whoami"); echo
```

У відповіді має бути `@mxbot:localhost`. Що робить програма і які бувають помилки, описано в самовчителі, крок 0.11.2.

⚠️ Файл `.env` ніколи не комітимо й нікому не надсилаємо.

---

## Частина 9. Щоденна робота на двох комп'ютерах

### Почали працювати

```bash
cd ~/projects/mxflow
git switch feat/core-routing
git pull
uv sync --locked --all-extras
```

`uv sync` потрібен на випадок, якщо на іншому комп'ютері додали залежність.

### Закінчили працювати

```bash
git add -A
git commit -m "feat(core): що саме зроблено"
git push
```

Не встигли закінчити крок? Коміт `wip: ...` цілком нормальний: під час злиття PR усі коміти об'єднаються в один.

**Головне правило: не вставайте з-за комп'ютера без `git push`.**

### Після злиття PR

Робоча гілка більше не потрібна. На обох комп'ютерах:

```bash
git switch main
git pull
git fetch --prune
```

Нову гілку створюйте вже від свіжого `main`. Її назву підставляйте в команди вище замість `feat/core-routing`.

### Типові ситуації

**`cannot pull with rebase: You have unstaged changes`** — є незбережені зміни. Збережіть їх комітом і повторіть
`git pull`.

**`git push` відхилено, `fetch first`** — на GitHub є коміти з іншого комп'ютера:

```bash
git pull
git push
```

**`CONFLICT` під час `git pull`** — той самий рядок змінено на обох комп'ютерах. Відкрийте файл у VS Code, виберіть
потрібний варіант, збережіть і виконайте:

```bash
git add -A
git rebase --continue
```

Передумали? `git rebase --abort` поверне все, як було до `git pull`.

⚠️ Не використовуйте `git push --force`, щоб «полагодити» помилку: так можна стерти роботу з іншого комп'ютера.

---

## Контрольний список

- [ ] `wsl --list --verbose` показує Ubuntu з версією 2
- [ ] `ssh -T git@github.com` вітається з `PythonForViktor`
- [ ] `git status` показує гілку `feat/core-routing`
- [ ] `uv run pytest` зелений
- [ ] у VS Code є напис `WSL: ...`
- [ ] Claude Code пам'ятає, де ви зупинилися (за бажанням)
- [ ] `docker compose ... ps` показує `healthy` (коли знадобиться стенд)

## Офіційні джерела

- [WSL](https://learn.microsoft.com/en-us/windows/wsl/install)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [GitHub CLI](https://github.com/cli/cli/blob/trunk/docs/install_linux.md)
- [Docker Engine для Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Claude Code](https://code.claude.com/docs/en/setup)
