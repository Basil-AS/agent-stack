<p align="center">
  <img src="docs/assets/hero.svg" alt="Agent Stack — единый каталог навыков для Codex и Antigravity" width="100%">
</p>

<h1 align="center">Agent Stack</h1>
<p align="center">
  Руководства для AI-агентов в терминале и облаке. Установщик набора Codex и Antigravity для macOS.<br>
  Один инженерный цикл, общий каталог навыков и специализированные инструменты без конкурирующих оркестраторов.
</p>

<p align="center">
  <a href="#настройка-агентов">Руководства</a> ·
  <a href="docs/instructions.md">Промпты</a> ·
  <a href="docs/git-signing.md">Git и подпись</a> ·
  <a href="#быстрый-старт">Установщик</a> ·
  <a href="#каталог-навыков">Навыки</a> ·
  <a href="#инструменты-cli">CLI</a> ·
  <a href="#как-это-работает">Архитектура</a> ·
  <a href="#безопасность-и-обновления">Безопасность</a>
</p>

<p align="center">
  <a href="install-agent-stack.sh"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/installer.svg"><img src="docs/assets/installer-light.svg" alt="Открыть и скачать установщик macOS" width="46%"></picture></a>
  <a href="AGENTS.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/rules.svg"><img src="docs/assets/rules-light.svg" alt="Открыть глобальные правила агента" width="46%"></picture></a>
</p>

## Настройка агентов

| Где работаете | С чего начать |
|:---|:---|
| **Терминал** | [Установить Claude Code, Codex или Antigravity](docs/macos.md) на macOS, Linux, Windows или WSL. |
| **Браузер** | [Настроить Antigravity Web, Codex Cloud, ChatGPT, Gemini и Claude](docs/web.md). Там же памятка для Copilot, Cursor и OpenCode. |
| **Инструкции и системные промпты** | [Выбрать нужный слой](docs/instructions.md), скопировать личный текст, проектный шаблон или навык. |
| **SSH, VM, контейнер или облако** | [Подготовить окружение проекта](docs/environments.md) и проверить его из оболочки агента. |
| **Git и GitHub** | [Проверить gh, SSH и доступные ключи](docs/git-signing.md), выбрать подпись и подтвердить её. |

### Первая проверка Git

В клоне Agent Stack запустите:

```bash
python3 scripts/git-doctor.py
python3 scripts/git-doctor.py --repo /path/to/project --github --probe
```

Первая команда выполняет местную диагностику. Вторая проверяет GitHub и пробует подписать временный объект Git. В Windows используйте `py -3` вместо `python3`. [Как прочитать результат и настроить подпись](docs/git-signing.md).

## Быстрый старт

**Требования:** macOS (Apple Silicon или Intel), Homebrew, Git, доступ к GitHub и npm. Codex и Antigravity должны быть установлены отдельно. Установщик проверяет Node.js и Python и добавляет необходимые утилиты.

1. Откройте [install-agent-stack.sh](install-agent-stack.sh) и скачайте исходный файл через **Download raw file**. Перед запуском ознакомьтесь с его содержимым.
2. Запустите проверку окружения, затем установку:

```bash
cd ~/Downloads
bash install-agent-stack.sh --check
bash install-agent-stack.sh
```

3. Перезапустите Codex и Antigravity.

Для доступа к GitHub и подписи коммитов используйте [отдельное руководство](docs/git-signing.md). Для Linux, Windows и облака начните с [таблицы сценариев](#настройка-агентов).

> [!NOTE]
> `--check` не записывает файлы; `--self-test` проверяет внутреннюю логику без загрузок. Полная установка на физическом Mac пока не подтверждена. Проверки браузера выполняются самим установщиком при полноценном запуске.

## Каталог навыков

Навыки устанавливаются из указанных upstream-репозиториев. Для специализированных наборов выбираются конкретные навыки, а не все плагины сразу.

| Область | Источник | Что используется |
|:---|:---|:---|
| Инженерный цикл | [Addy Osmani Agent Skills](https://github.com/addyosmani/agent-skills) | Основной набор: планирование, реализация, тестирование, анализ и проверка. Исключены `frontend-ui-engineering`, `browser-testing-with-devtools` и `using-agent-skills`. |
| Выбор решений | [Everything Claude Code](https://github.com/affaan-m/ECC) | Только `search-first`: поиск существующих инструментов и зрелых библиотек. |
| Свежие технологии | [Last30Days](https://github.com/mvanhorn/last30days-skill) | Обзор свежих публичных сигналов сообщества, когда это полезно; факты проверяются по первоисточникам. |
| Документация | [Context7](https://github.com/upstash/context7) | CLI `ctx7` и `find-docs`; актуальные справочники и API. |
| Браузер | [Agent Browser](https://github.com/vercel-labs/agent-browser) | CLI и discovery skill; UI-проверки, взаимодействия, скриншоты, видео и диагностика. |
| Сайты и лендинги | [Taste Skill](https://github.com/Leonxlnx/taste-skill) | `design-taste-frontend`. |
| Продуктовый дизайн | [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Только ядро `ui-ux-pro-max`: дизайн приложений, дашбордов, Mini Apps и дизайн-систем. Без шести дополнительных пересекающихся навыков. |
| Аудит интерфейса | [Impeccable](https://github.com/pbakaus/impeccable) | CLI-детектор: дополнительная проверка исходников интерфейса, не отдельный визуальный руководитель. |
| React и веб-стандарты | [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | Только `react-best-practices`, `composition-patterns`, `web-design-guidelines` (инженерия, доступность и аудит; без деплоя на Vercel). |
| Android | [Google Android Skills](https://github.com/android/skills) | Официальный каталог Google вне глобального discovery, в `reference-packs/android`; выбираются только нужные навыки по манифесту. |
| Compose | [Compose Skill](https://github.com/Meet-Miyani/compose-skill) | Справочный набор по архитектуре и UI, загружаемый по необходимости. |
| Compose Performance | [Skydoves](https://github.com/skydoves/compose-performance-skills) | Справочные навыки диагностики стабильности, рекомпозиций и производительности. |
| Kotlin | [Kotlin Agent Skills](https://github.com/Kotlin/kotlin-agent-skills) | Справочный набор Kotlin; для Android приоритет у официальных Android Skills. |
| Telegram | [telegram-development](skills/telegram-development/SKILL.md) | Единый собственный навык: Bot API, Rich Messages, Widgets, Mini Apps, Stars, tgcloud, MTProto и проверка актуальности API/SDK. |
| Python | [Astral Agent Plugins](https://github.com/astral-sh/agent-plugins) | `uv`, `ruff`, `ty`. |
| Bash | [Wshobson Agents](https://github.com/wshobson/agents) | `bash-defensive-patterns`, `bats-testing-patterns`, `shellcheck-configuration`. |
| Безопасность | [Trail of Bits Skills](https://github.com/trailofbits/skills) | `sharp-edges`, `agentic-actions-auditor` (ИИ в GitHub Actions), `supply-chain-risk-auditor` (риски зависимостей); `insecure-defaults` — справочный корпус, без запуска Claude-специфичного workflow. |
| Диаграммы | [Diagram Design](https://github.com/cathrynlavery/diagram-design) | Схемы архитектуры и технической документации; Mermaid — для простых поддерживаемых схем. |

## Инструменты CLI

| Направление | Инструменты |
|:---|:---|
| GitHub и управление релизами | `gh`, Git |
| Проверка CI/CD | `actionlint`, `zizmor` |
| SBOM и происхождение артефактов | `syft`, `gh attestation verify` |
| Браузерные проверки | `agent-browser` |
| Документация | `ctx7` |
| Дизайн и проверка интерфейса | `uipro`, `impeccable` |
| Анимированные SVG-схемы | [`wirepulse`](https://github.com/Rynia/wirepulse) — генерация из `.wp`/Mermaid и проверка SVG для GitHub README |
| Сценарии, GIF и видео | `vhs`, `ffmpeg`, `gifsicle` |
| Bash | `shellcheck`, `shfmt`, `bats` |
| Python | `uv`, `ruff`, `ty` |
| Поиск и обработка данных | `rg`, `jq` |

## Как это работает

```mermaid
flowchart TD
    U["Запрос пользователя"] --> H["Codex / Antigravity"]
    H --> R["AGENTS.md · маршрутизация"]
    R --> A["Исследование: поиск, актуальные API"]
    A --> B["Архитектура, реализация, профильные навыки"]
    B --> C["Тесты, безопасность, UI и браузер"]
    C -->|Есть дефекты| B
    C -->|Проверки пройдены| D["README, схемы, демонстрации"]
    D --> E["Готовый результат"]
    E -->|Если разрешено| F["GitHub · CI/CD · релиз и attestations"]
```

Сборка использует общий каталог `~/.agents/skills/` и отдельные глобальные инструкции Codex и Antigravity. Официальный Android, Compose, Kotlin и Insecure Defaults размещаются отдельно как справочные библиотеки для загрузки по необходимости. Это сокращает объём глобального обнаружения; дополнительные UI/UX Pro Max навыки и старый DevTools MCP не добавляются.

- `~/.codex/AGENTS.md` — правила Codex (либо активный `AGENTS.override.md`).
- `~/.gemini/AGENTS.md` — правила Antigravity.
- `~/.local/share/universal-agent-stack/` — изолированные npm-инструменты, манифест, резервные копии и пять on-demand библиотек (`android`, `compose-kit`, `compose-performance`, `kotlin`, `insecure-defaults`).
- Установщик показывает число управляемых глобальных навыков и байты их YAML-метаданных (это не точный подсчёт токенов). Правила около 15 КБ; при превышении 24 000 байт объединённого файла Antigravity установка остановится до изменения конфигурации, а `--check` покажет предупреждение. Включаемые извне файлы могут дополнительно увеличить объём. См. [лимиты правил](https://antigravity.google/docs/rules/) и [навыков](https://antigravity.google/docs/skills/).

Один основной workflow дополняется профильными навыками. Для веб-задач глобальным браузерным драйвером служит Agent Browser. Firefox используется, если поддерживается установленной версией; отсутствие нужного браузера или реального устройства отмечается как ограничение. Уже существующие тестовые зависимости проектов не заменяются автоматически.

Для статических схем используются Mermaid и Diagram Design. Wirepulse подключается только при необходимости анимировать архитектурный поток: `wirepulse build architecture.wp -o docs/architecture.svg`, затем `wirepulse validate docs/architecture.svg`. Исходник схемы сохраняется; для GitHub проверяется отображение и предусмотрен статический вариант.

**Режим без дублирования:** не добавляются Superpowers, полный ECC, Compound Engineering, Oh My Codex, Playwright MCP, Context7 MCP и Chrome DevTools MCP. Ранее настроенные сторонние MCP и правила сохраняются; установщик сообщает о пересечениях.

## Безопасность и обновления

| Команда | Действие |
|:---|:---|
| `bash install-agent-stack.sh --check` | Аудит окружения без записи. |
| `bash install-agent-stack.sh --self-test` | Локальные тесты самой логики установщика. |
| `bash install-agent-stack.sh` | Установка или повторная синхронизация. |
| `bash install-agent-stack.sh --update` | Явное обновление управляемых upstream-навыков и npm-инструментов. |
| `bash install-agent-stack.sh --adopt-existing` | Разрешить заменить одноимённые конфликтующие навыки с резервной копией. |

По умолчанию Git-ревизии выбираются с выдержкой не менее семи дней по дате коммита, а их SHA и версии npm-инструментов сохраняются в локальном манифесте. Эта выдержка — дополнительная мера, а не проверка криптографической подписи или гарантия отсутствия уязвимостей; на npm-пакеты она не распространяется. Отключить выдержку можно явно через `--min-age-days 0`.

Локальные правила пользователя сохраняются. Установщик обслуживает только собственные маркерные блоки и управляемые файлы; прежние записи браузерного MCP удаляются из Codex, Antigravity App и CLI только при точном совпадении с созданными предыдущей версией установщика. Ранее управляемые, неизменённые Android/UI/UX-навыки, перенесённые в справочные наборы или исключённые, удаляются из глобального каталога с резервной копией. Неуправляемые конфигурации не отключаются автоматически.

[AGENTS.md](AGENTS.md) задаёт правила использования актуальной документации, реального тестирования, приватности, Git-авторства, подписания коммитов и GitHub-автоматизации. Создание релизов, публикация артефактов и изменение доступа производятся только в согласованных границах. Доступность GitHub Artifact Attestations и неизменяемых релизов зависит от настроек репозитория и тарифа.

---

**Структура репозитория**

```text
agent-stack/
├── README.md
├── AGENTS.md
├── install-agent-stack.sh
├── LICENSE
├── .github/workflows/ci.yml
├── scripts/git-doctor.py · embed-telegram-skill.py
├── skills/telegram-development/
├── tests/
└── docs/
    ├── macos.md · web.md · environments.md
    ├── instructions.md · git-signing.md
    ├── examples/
    └── assets/
```

Собственный `telegram-development` хранится в `skills/telegram-development/`. Установщик содержит сгенерированную копию для автономной установки (CI проверяет совпадение); при правках запустите `python3 scripts/embed-telegram-skill.py`. Другие Telegram-навыки не устанавливаются автоматически; уже имеющиеся пересечения только отмечаются аудитом. Проверка актуальности обращается к официальным справочникам без токенов, не меняет код и не выполняет деплой. См. [инструкции по использованию](docs/telegram.md).

Сами upstream-скиллы не копируются в этот репозиторий: их загружает установщик по указанным источникам. Собственные исходники и правила этого репозитория доступны по [MIT](LICENSE). Каждый upstream-компонент сохраняет свою лицензию.
