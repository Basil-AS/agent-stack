<p align="center">
  <img src="docs/assets/hero.svg" alt="Agent Stack — единый каталог навыков для AI-агентов" width="100%">
</p>

<h1 align="center">Agent Stack</h1>
<p align="center">
  Универсальная инженерная среда для AI-агентов: один цикл разработки, выборочные навыки и необходимые инструменты.<br>
  macOS · Linux · Windows / WSL · SSH · облачные агенты
</p>

<p align="center">
  <a href="#быстрый-старт">Установка</a> ·
  <a href="#профили">Профили</a> ·
  <a href="#каталог-навыков">Каталог</a> ·
  <a href="#инструменты-cli">CLI</a> ·
  <a href="#как-это-работает">Архитектура</a> ·
  <a href="#безопасность-и-обновления">Безопасность</a> ·
  <a href="docs/instructions.md">Промпты</a>
</p>

<p align="center">
  <a href="install-agent-stack.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/installer.svg"><img src="docs/assets/installer-light.svg" alt="Открыть универсальный Python-установщик" width="46%"></picture></a>
  <a href="AGENTS.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/rules.svg"><img src="docs/assets/rules-light.svg" alt="Открыть общие правила агента" width="46%"></picture></a>
</p>

## Быстрый старт

**Для простой задачи установка вообще не обязательна:** агент использует имеющийся терминал и проектные инструменты. Базовый установщик требует только Python 3.11+. Git и сеть нужны исключительно для выбранных внешних навыков; Node.js, Docker, браузер, Homebrew и MCP по умолчанию не нужны. Агент устанавливается отдельно.

Скачайте [install-agent-stack.py](install-agent-stack.py) как raw-файл или клонируйте репозиторий. Перед выполнением проверьте исходник.

```bash
python3 install-agent-stack.py --list-profiles
python3 install-agent-stack.py --profile bash --plan
python3 install-agent-stack.py --profile bash
```

Универсальная точка входа — Python, без зависимости от macOS и конкретного пакетного менеджера. В Windows PowerShell (без WSL и Git Bash):

```powershell
py -3 install-agent-stack.py --check
py -3 install-agent-stack.py --profile bash
```

Если Python установлен без лаунчера `py`, используйте `python install-agent-stack.py`. На macOS, Linux, WSL и других системах с Bash доступен эквивалентный автономный [Bash-вариант](install-agent-stack.sh). Для других ОС и AI-агентов предусмотрен переносимый экспорт: нужны только совместимые Python 3.11+ и Git, а специализированные CLI зависят от платформы.

Если `--check` сообщает об ошибке JSON, он показывает конкретный файл и позицию ошибки; пустые необязательные конфигурации и UTF-8 BOM поддерживаются. Непустой повреждённый файл не переписывается автоматически. [Диагностика](docs/profiles.md#диагностика-конфигурации).

По умолчанию новая установка выбирает **`minimal` — только общие правила, 0 внешних навыков, 0 инструментов и 0 сетевых загрузок**. Выбирайте `core` для полного инженерного цикла и специализированные профили для задачи. Повторный запуск без профилей сохраняет прежний выбор; старые установки без списка профилей не мигрируют автоматически. Явное изменение набора заменяет только управляемые навыки, сохраняя локальные правки и резервные копии.

### Где работаете

| Среда | Как подключить |
|:---|:---|
| Codex / Antigravity на macOS, Linux или Windows | Python-установщик; общий каталог навыков и управляемые блоки правил. [Терминальные агенты](docs/macos.md). |
| Claude Code, OpenCode, Cursor и другие | Экспортируйте выбранные навыки и подключите их по нативным правилам хоста. |
| Codex Cloud, Antigravity Web, ChatGPT, Gemini, Claude | Используйте профильные папки навыков / экспорт и поддерживаемую настройку проекта или аккаунта. [Веб и персонализация](docs/web.md). |
| SSH, VM, контейнер, CI | Выполните установку/экспорт в нужном окружении с отдельным доступом к зависимостям. [Окружение проекта](docs/environments.md). |
| Git, SSH-ключи и подпись | [Git Doctor и диагностика](docs/git-signing.md). |

Для переносимого комплекта без изменения конфигурации агентов:

```bash
python3 install-agent-stack.py --profile telegram --export-dir ./agent-stack-export
```

Экспорт содержит `skills/`, `reference-packs/` (если нужны) и `AGENTS.md`. Подключите эти файлы способом, предусмотренным вашим агентом; справочные папки сохраняйте рядом с экспортированными правилами. Не публикуйте локальный экспорт с его манифестом и резервными копиями. Подробности — [профили и переносимость](docs/profiles.md).

## Профили

Профили независимы: `bash` не подключает `core`, `web`, `design` или `docs`. Общие правила действуют всегда. Устанавливаются **только явно выбранные навыки**; CLI опциональны и не устанавливаются без отдельного разрешения. `--check` и `--plan` — диагностика, не список обязательных установок.

| Профиль | Когда нужен | Профильные источники |
|:---|:---|:---|
| **minimal** | Простая задача, существующая среда | Только общие правила, без загрузок |
| **core** | Полный инженерный цикл | Addy Osmani Agent Skills, ECC search-first, Context7 find-docs |
| **web** | Сайты, React, расширения, браузерное тестирование | Vercel Agent Skills, Agent Browser |
| **design** | Лендинги, приложения, UX и дизайн-системы | Taste Skill, UI/UX Pro Max |
| **telegram** | Боты, Rich Messages, Mini Apps, Serverless | [telegram-development](docs/telegram.md) |
| **homelab** | Серверы, Proxmox, Linux, контейнеры, сети | [homelab-infrastructure](docs/homelab.md) |
| **bash** | Shell, автоматизация, системные скрипты | Wshobson Agents — Bash |
| **python** | Python-проекты | Astral Agent Plugins |
| **android** | Android, Kotlin, Jetpack Compose | Google Android Skills, Kotlin, Compose references |
| **security** | Углублённый аудит | Trail of Bits |
| **research** | Исследование актуальных технологий | Last30Days, CLI Context7 |
| **docs** | Диаграммы, технические демонстрации | Diagram Design, Wirepulse/VHS |
| **github** | CI/CD, GitHub, релизы и attestations | Штатный Git/gh и специализированные анализаторы |
| **all** | Полный доступный каталог | Все профили; используйте только при необходимости |

Примеры сочетаний:

```bash
python3 install-agent-stack.py --profile core --profile web --profile design
python3 install-agent-stack.py --profile telegram --profile python
python3 install-agent-stack.py --profile homelab --profile bash
python3 install-agent-stack.py --profile security --profile github
```

`design` использует генератор UI/UX Pro Max (`uipro`): поставьте его заранее либо разрешите установку через `--with-tools` на поддерживаемой платформе. Остальные навыки можно синхронизировать без автоматической установки дополнительных CLI. На Windows системные и npm-инструменты готовятся штатным способом вручную; на Linux системные пакеты тоже устанавливаются пользователем. На macOS с `--with-tools` применяются Homebrew и изолированный npm, на Linux — изолированный npm при наличии Node.js.

## Каталог навыков

### 1. Инженерный цикл · core

[Addy Osmani Agent Skills](https://github.com/addyosmani/agent-skills) — единственный основной workflow, с явным списком навыков, а не весь upstream-плагин. Используйте по стадии задачи.

| Категория | Навыки |
|:---|:---|
| Требования и идеи | `interview-me`, `idea-refine`, `spec-driven-development`, `constraint-driven-development` |
| Планирование | `planning-and-task-breakdown` |
| Реализация и тесты | `incremental-implementation`, `test-driven-development`, `api-and-interface-design` |
| Контекст и фактчекинг | `context-engineering`, `source-driven-development`, `doubt-driven-development` |
| Диагностика, ревью, качество | `debugging-and-error-recovery`, `code-review-and-quality`, `code-simplification`, `security-and-hardening`, `performance-optimization` |
| Git, CI, релизы | `git-workflow-and-versioning`, `ci-cd-and-automation`, `deprecation-and-migration`, `shipping-and-launch` |
| Документация и эксплуатация | `documentation-and-adrs`, `observability-and-instrumentation` |

**Почему не Superpowers одновременно:** [Superpowers](https://github.com/obra/superpowers) — сильная самостоятельная инженерная методология, но её brainstorming, планирование, TDD, debugging, review и verification пересекаются с выбранным ядром. Добавление второго полного workflow увеличивает контекст и риск конкурирующих инструкций. Здесь его функции уже обеспечены Addy; не устанавливаем также полный ECC, Compound Engineering и прочие мета-оркестраторы.

### 2. Исследование и актуальные API

| Источник | Отобрано | Роль |
|:---|:---|:---|
| [Everything Claude Code](https://github.com/affaan-m/ECC) · core | `search-first` | Найти готовые библиотеки и решения перед собственной реализацией. |
| [Context7](https://github.com/upstash/context7) · core/research | `find-docs`; CLI `ctx7` по выбору | Версионные документы и API; не заменяет проверку первоисточника. |
| [Last30Days](https://github.com/mvanhorn/last30days-skill) · research | `last30days` | Свежие сигналы сообщества; не источник контрактов API. |

### 3. Веб, интерфейсы и браузер

| Источник | Профиль / навык | Чёткая роль |
|:---|:---|:---|
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | web · `vercel-react-best-practices`, `vercel-composition-patterns`, `web-design-guidelines` | React, композиция компонентов, веб-стандарты и аудит. Без привязки к Vercel-деплою. |
| [Agent Browser](https://github.com/vercel-labs/agent-browser) | web · `agent-browser` | Реальное браузерное тестирование и диагностика; один управляемый драйвер. |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | design · `design-taste-frontend` | Визуальный лидер для сайтов и лендингов. |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | design · только `ui-ux-pro-max` | Визуальный лидер для приложений, дашбордов, Mini Apps и дизайн-систем. |
| [Impeccable](https://github.com/pbakaus/impeccable) | design · CLI | Дополнительная статическая проверка UI, не конкурирующий дизайн-скилл. |

Не включаются Addy `using-agent-skills`, `frontend-ui-engineering`, `browser-testing-with-devtools`, `accessibility-engineering`: маршрутизация, UI, браузер и веб-аудит уже имеют владельцев. Выбирайте одного визуального лидера; для не-визуальных задач дизайн-профиль не нужен. Не добавляются отдельные Playwright/DevTools MCP поверх существующего драйвера.

### 4. Платформы и языки

| Источник | Профиль / выбранные навыки | Роль |
|:---|:---|:---|
| [Telegram Development](skills/telegram-development/SKILL.md) | telegram · `telegram-development` | Bot API, Rich Messages, Mini Apps, Widgets, Stars, tgcloud, SDK и проверка актуальности. |
| [Homelab Infrastructure](skills/homelab-infrastructure/SKILL.md) | homelab · `homelab-infrastructure` | Proxmox, KVM, LXC/OCI, Fedora/Linux, Docker/Podman/Quadlet, вложенная архитектура, сети, резервирование и проверка актуальности. |
| [Wshobson Agents](https://github.com/wshobson/agents) | bash · `bash-defensive-patterns`, `bats-testing-patterns`, `shellcheck-configuration` | Bash, тесты сценариев, статический анализ. |
| [Astral Agent Plugins](https://github.com/astral-sh/agent-plugins) | python · `uv`, `ruff`, `ty` | Зависимости, линт/форматирование, типизация Python. |
| [Google Android Skills](https://github.com/android/skills) | android · `android` — официальный справочный пакет | Android API и инструменты; выбираются только нужные разделы из манифеста. |
| [Kotlin Agent Skills](https://github.com/Kotlin/kotlin-agent-skills), [Compose Skill](https://github.com/Meet-Miyani/compose-skill), [Skydoves](https://github.com/skydoves/compose-performance-skills) | android · `kotlin`, `compose-kit`, `compose-performance` — справочные пакеты | Kotlin, Compose и измерение производительности. Официальное Android-руководство имеет приоритет; не загружаются целиком в общий discovery. |

### 5. Безопасность, инфраструктура и документация

| Источник | Профиль / навык | Роль |
|:---|:---|:---|
| [Trail of Bits Skills](https://github.com/trailofbits/skills) | security · `sharp-edges`, `agentic-actions-auditor`, `supply-chain-risk-auditor` | Целевые проверки опасных API, агентных CI-workflows и поставок. Не заменяют общее ревью. |
| [Trail of Bits Insecure Defaults](https://github.com/trailofbits/skills) | security · справочный корпус `insecure-defaults` | Аудит небезопасных значений и fail-open; без запуска Claude-специфичного workflow. |
| [Diagram Design](https://github.com/cathrynlavery/diagram-design) | docs · `diagram-design` | Сложные схемы архитектуры; Mermaid для простых поддерживаемых схем. |
| [Wirepulse](https://github.com/Rynia/wirepulse) | docs · CLI | Анимации SVG с проверкой исходников, только если они нужны. |

## Инструменты CLI

| Задача / профиль | Инструменты |
|:---|:---|
| core · поиск и данные | `rg`, `jq` |
| research · справочники | `ctx7` |
| web · реальные UI-проверки | `agent-browser` |
| design · UX и статический аудит | `uipro`, `impeccable` |
| bash · скрипты | `shellcheck`, `shfmt`, `bats` |
| python · разработка | `uv`, `ruff`, `ty` |
| docs · схемы и демонстрации | `wirepulse`, `vhs`, `ffmpeg`, `gifsicle` |
| github · доставка и безопасность CI | `git`, `gh`, `actionlint`, `zizmor`, `syft`, `gh attestation verify` |

Установщик не заменяет проектные менеджеры зависимостей, SDK, рантаймы или проверенные тестовые инструменты. `--plan` показывает выбранные навыки и отдельно **необязательные** CLI, `--check` — локальное состояние. Не устанавливайте отсутствующую утилиту, пока она реально не нужна для текущей задачи. `--with-tools` не требуется для использования уже установленных инструментов.

## Как это работает

```mermaid
flowchart TD
    U["Задача пользователя"] --> H["Нативный AI-агент"]
    H --> R["AGENTS.md · единый инженерный цикл"]
    R --> P["Выбранные профили"]
    P --> S["Нужные навыки и справочники"]
    P --> T["Только нужные инструменты"]
    S --> B["Реализация и проверки"]
    T --> B
    B -->|Есть дефекты| B
    B --> D["Проверенный результат"]
    D -->|Если разрешено| F["GitHub · CI/CD · релиз"]
```

- Общие навыки: `~/.agents/skills/` (для Codex/Antigravity); у других хостов нативный путь может отличаться.
- Общие правила: управляемые блоки в `~/.codex/AGENTS.md` и `~/.gemini/AGENTS.md` (учитывается Codex override).
- Справочные пакеты и изолированный кэш инструментов: `~/.local/share/universal-agent-stack/`. При экспорте — в выбранной папке, без изменения конфигурации хоста.
- Навыки активирует агент по задаче; установка профилей не означает загрузку всего текста в контекст или автоматический запуск всех CLI.

Один источник реализации — `install-agent-stack.py`. Автономный Shell-вариант и встроенные собственные навыки генерируются из канонических файлов; CI проверяет совпадение. Подробности: [профили](docs/profiles.md), [правила](AGENTS.md).

## Безопасность и обновления

| Команда | Действие |
|:---|:---|
| `--list-profiles` | Каталог без изменений. |
| `--profile NAME --plan` | План выбранного набора без загрузок и записи. |
| `--check` | Только аудит; отсутствующие необязательные CLI не требуют действий. |
| `--self-test` | Локальные проверки установщика без сети. |
| `--update` | Явное обновление выбранных навыков по манифесту. |
| `--with-tools` | Явное разрешение на provisioning всех CLI выбранных профилей; не нужно для обычной установки навыков. |
| `--adopt-existing` | Разрешить заменить конфликтующий одноимённый управляемый навык с резервной копией. |

По умолчанию Git-ревизии выбираются с выдержкой не менее семи дней; SHA и версии npm-инструментов сохраняются в локальном манифесте. Выдержка не равна проверке подписи или отсутствию уязвимостей. При явном переключении профилей удаляются только неизменённые управляемые навыки с резервной копией; локально изменённые и неуправляемые файлы сохраняются. Ранее установленные CLI остаются кэшем, не запускаются неявно.

Установщик не изменяет Git-авторство, подпись, доступ и секреты. Политика приватности и разрешений — [AGENTS.md](AGENTS.md); диагностика — [Git Doctor](docs/git-signing.md). Не подтверждены все реальные upstream-загрузки и полный запуск на физических машинах каждой ОС; CI проверяет переносимую логику и тестовые сценарии.

---

**Лицензия:** собственные правила, код и навыки — [MIT](LICENSE). Upstream-компоненты загружаются из своих репозиториев и сохраняют лицензии. Проекты, указанные как архитектурные источники, не устанавливаются автоматически целиком.
