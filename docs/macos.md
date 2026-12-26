# Терминальные агенты

[Главная](../README.md) · [Веб и персонализация](web.md) · [Окружение проекта](environments.md)

## 1. Установите нужный CLI

### macOS

Проверьте Git командой `git --version`. Если macOS предложит установить инструменты разработчика, можно сделать это через `xcode-select --install`. Для вариантов через Homebrew понадобится [Homebrew](https://brew.sh/).

| Агент | Установка | Проверка и первый запуск |
|:---|:---|:---|
| Claude Code | `brew install --cask claude-code` | `claude --version`, затем `claude` из каталога проекта |
| OpenAI Codex | `brew install --cask codex` | `codex --version`, затем `codex` из каталога проекта |
| Google Antigravity | Официальный CLI-установщик ниже | `agy --version`, затем `agy` из каталога проекта |

При первом запуске войдите через интерфейс выбранного CLI. Для Codex вход через ChatGPT нужен для функций, привязанных к аккаунту или рабочему пространству. Если Antigravity уже установлен, начните с `agy --version`.

Официальные инструкции: [Claude Code](https://code.claude.com/docs/en/setup) · [Codex](https://github.com/openai/codex#readme) · [Antigravity CLI](https://antigravity.google/docs/getting-started/?tab=cli).

Для Antigravity можно скачать скрипт, просмотреть его и затем запустить:

```bash
installer="$(mktemp)"
curl -fsSL https://antigravity.google/cli/install.sh -o "$installer" &&
  less "$installer"
```

Если загрузка прошла успешно и просмотренный скрипт подходит, выполните в той же оболочке:

```bash
bash "$installer"
rm -f "$installer"
```

Если `agy` установлен в `~/.local/bin`, но терминал не находит команду, добавьте `export PATH="$HOME/.local/bin:$PATH"` в `~/.zshrc` и откройте новый терминал. В Bash используйте файл запуска вашей оболочки. Проверьте путь через `command -v agy`.

### Linux, Windows и WSL

| Среда | Что сделать |
|:---|:---|
| Linux или SSH-сервер | Используйте Linux-установку выбранного агента по ссылкам выше. Войдите в аккаунт поддерживаемым методом из этого сеанса. |
| Windows | Установите Git for Windows и используйте официальный установщик агента для PowerShell или WinGet, если он предусмотрен. Проверьте `Get-Command claude`, `Get-Command codex` или `Get-Command agy` для установленного клиента. |
| WSL | Установите агента, зависимости и личные инструкции внутри выбранного дистрибутива. Работайте из Linux-терминала и проверьте `git --version` там же. |

Для GitHub установите [GitHub CLI](https://cli.github.com/) в той же среде. Затем выполните [диагностику Git и SSH](git-signing.md).

## 2. Задайте личные и проектные правила

| Агент | Личный файл | Общие инструкции проекта |
|:---|:---|:---|
| Claude Code | `~/.claude/CLAUDE.md` или `$CLAUDE_CONFIG_DIR/CLAUDE.md` | `CLAUDE.md` в корне или `.claude/CLAUDE.md`. Современные версии также поддерживают `AGENTS.md` при определённых настройках. |
| Codex | `~/.codex/AGENTS.md` или `$CODEX_HOME/AGENTS.md`. Непустой `AGENTS.override.md` имеет приоритет в том же каталоге. | `AGENTS.md` от корня проекта до рабочего каталога. |
| Antigravity | `~/.gemini/AGENTS.md` | `AGENTS.md`, `GEMINI.md` и правила из `.agents/rules/`. |

Создайте только нужный личный файл или дополните существующий. Для короткого старта скопируйте [общие предпочтения](examples/personal-instructions.md) и при необходимости добавьте свои правила Git из [раздела об атрибуции](environments.md#атрибуция-коммитов). Секреты и приватные данные держите отдельно.

Если команда уже ведёт один `AGENTS.md`, а Claude Code в вашем сеансе его не загрузил, добавьте в корневой `CLAUDE.md` строку `@AGENTS.md` или настройте режим чтения обоих файлов через `/config`. Проверьте итог в `/memory`. [Загрузка правил Claude Code](https://code.claude.com/docs/en/memory) · [Правила Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Правила Antigravity](https://antigravity.google/docs/rules/).

Для повторяемых задач скачайте папку [my-github-rules](examples/my-github-rules/) внутри ZIP-архива репозитория или возьмите её из клона и положите в `~/.agents/skills/` для Codex и Antigravity. Для Claude Code используйте `~/.claude/skills/` или каталог `skills/` внутри `CLAUDE_CONFIG_DIR`. Открывайте навык по имени: `$my-github-rules` в Codex, `/my-github-rules` в Antigravity и Claude Code. [Codex Skills](https://learn.chatgpt.com/docs/build-skills) · [Antigravity Skills](https://antigravity.google/docs/skills/) · [Claude Code Skills](https://code.claude.com/docs/en/skills).

> [!TIP]
> Если нужны полный набор навыков и утилиты Agent Stack для Codex и Antigravity, выполните [быстрый старт установщика](../README.md#быстрый-старт). Для одних личных правил достаточно шагов выше.

## 3. Проверьте в новом сеансе

1. Откройте нужный репозиторий в CLI. В Claude Code проверьте `/memory`. В Codex и Antigravity начните новый чат после изменения файлов.
2. Отправьте: «Перечисли применимые пользовательские и проектные инструкции. Назови команду проверки проекта и текущую модель, если интерфейс её показывает. Файлы не меняй».
3. Сверьте ответ с файлами, рабочим каталогом и текущим выбором модели. Для проверки навыка вызовите его по имени без команды на установку или публикацию.
4. Если правила не видны, проверьте переопределение домашнего каталога агента, рабочую папку и наличие другого файла правил для того же уровня. Если меняли PATH, сравните `command -v имя-команды` в обычном терминале и в окружении агента.

См. также [выбор уровня инструкций](instructions.md) и [настройку окружения проекта](environments.md).
