<p align="center">
  <img src="docs/assets/hero.svg" alt="Agent Stack — универсальная инженерная среда для AI-агентов" width="100%">
</p>

<h1 align="center">Agent Stack</h1>
<p align="center">
  Один набор правил, лучшие специализированные навыки и инструменты по задаче.<br>
  macOS · Linux · Windows / WSL · SSH · контейнеры · облачные агенты
</p>

<p align="center">
  <a href="#установка-через-ai-агента">Промпт для агента</a> ·
  <a href="#каталог-навыков">Каталог навыков</a> ·
  <a href="#профили">Профили</a> ·
  <a href="#ручная-установка">Ручная установка</a> ·
  <a href="#инструменты-cli">CLI</a> ·
  <a href="#документация">Документация</a>
</p>

## Установка через AI-агента

**Скопируйте промпт целиком в Codex, Antigravity, Claude Code, OpenCode или другого агента.** Он сам определит задачу, проверит окружение, подберёт навыки и подключит только то, что действительно нужно. Для простой работы в терминале может не понадобиться вообще ничего устанавливать.

```text
Настрой Agent Stack для моей текущей задачи и среды:
https://github.com/Basil-AS/agent-stack

1. Определи задачу из текущего диалога, проект, ОС, тип агента,
   доступные права, инструменты, зависимости и существующие навыки.
   Если задачи ещё нет, подготовь только минимальные общие правила.
2. Изучи README.md, AGENTS.md и docs/profiles.md из актуального
   репозитория (или указанной мной ветки). Проверь исходник установщика.
   Используй доступную GitHub-интеграцию или существующую копию;
   не клонируй репозиторий повторно без необходимости.
3. Выбери минимально достаточный набор профилей. Для простой команды
   используй имеющийся терминал без установки. minimal — только правила;
   core — полный инженерный цикл; bash, python, telegram, homelab, web,
   design, android, security, research, docs, github — независимые профили.
   Не подключай core или другие профили автоматически, если они не нужны.
4. Если установка нужна, проверь Python 3.11+ и при необходимости Git.
   Прочитай --list-profiles, --plan для выбранных профилей и --check.
   Отсутствующие необязательные CLI в отчёте НЕ являются требованиями
   к установке. Используй уже установленные инструменты и проектные тесты.
5. Подключи выбранные навыки через install-agent-stack.py с явными
   --profile NAME (повтори параметр для каждого нужного профиля).
   Python подходит для Windows, macOS и Linux; Bash-версия эквивалентна.
   Не используй --profile all, --with-tools, --update, sudo, системный
   пакетный менеджер или новые MCP по умолчанию. Если конкретный инструмент
   действительно необходим и отсутствует, объясни зачем и согласуй его
   установку. Не устанавливай Node.js, браузеры, Docker, ffmpeg или полный
   набор CI/дизайн-утилит ради простой задачи. Для design отдельно проверь uipro.
6. Сохрани существующие правила, настройки, навыки, секреты, Git-авторство
   и подписи. Не заменяй установленный набор профилей без согласования:
   явный выбор задаёт весь набор, а не добавляет профиль к прежним.
   Для другого агента или изолированной проектной среды используй
   --export-dir и поддерживаемый механизм подключения целых папок навыков.
   Не добавляй личную настройку или кэш в публичный репозиторий проекта.
7. Проверь результат: --check для фактического набора, при необходимости
   --self-test, доступность нужных навыков в самом агенте и проектные тесты.
   Если среда облачная и не допускает установку, используй доступный механизм
   навыков или предложи конкретный шаг подключения — не имитируй установку.
8. Для Telegram-ботов проверь общую базу владельца <owner>/telegram-core
   или источник из правил проекта. Подключай и обновляй её до совместимого
   стабильного релиза с фиксацией версии и тестами. Общий код не копируй.
9. Продолжай мою задачу с подходящими навыками. Кратко сообщи, что реально
   подключено, что использовано из существующего окружения, что пропущено
   как ненужное и какие проверки прошли или остались недоступны.
```

После промпта можно сразу написать задачу, например: «Исправь Bash-скрипт», «Сделай Telegram Mini App» или «Проверь вложенную виртуализацию Proxmox». Если контекст уже задан, повторять его не нужно.

> **Принцип:** сначала существующая среда, затем нужные навыки, только потом недостающие инструменты. Установка Agent Stack не означает установку всех компонентов.

## Профили

При новой установке без параметров выбирается **`minimal`**: правила, 0 внешних навыков, 0 дополнительных CLI, 0 сетевых загрузок самим установщиком. Каждый профиль независим — `bash` не подтягивает `core`, `web` или `docs`.

| Профиль | Когда нужен | Что подключается |
|:---|:---|:---|
| **minimal** | Простая задача, существующая среда | Общие правила |
| **core** | Полный цикл разработки | Addy Osmani Agent Skills, ECC search-first, Context7 find-docs |
| **telegram** | Боты, Rich Messages, Mini Apps, Serverless | [Telegram Development](#telegram-development) |
| **homelab** | Серверы, гипервизоры, контейнеры и сети | [Homelab Infrastructure](#homelab-infrastructure) |
| **bash** | Shell и автоматизация | Wshobson Agents — Bash |
| **python** | Python-разработка | Astral Agent Plugins |
| **web** | Сайты, React, расширения, браузерный QA | Vercel Agent Skills, Agent Browser |
| **design** | Интерфейсы, UX и дизайн-системы | Taste Skill, UI/UX Pro Max |
| **android** | Android, Kotlin и Jetpack Compose | Google Android Skills, Kotlin, Compose references |
| **security** | Углублённый аудит | Trail of Bits |
| **research** | Исследование технологий | Last30Days, опциональный CLI Context7 |
| **docs** | Архитектурные схемы и демонстрации | Diagram Design |
| **github** | CI/CD, GitHub, релизы и проверка поставок | GitHub CLI и анализаторы, без отдельного набора навыков |
| **all** | Полный каталог | Все профили, только по явному запросу |

Повторный запуск без `--profile` сохраняет текущий выбор. Несколько `--profile` образуют объединение, а не добавляются к манифесту автоматически. Старые установки без списка профилей не мигрируют сами. Для разовой задачи можно использовать изолированный экспорт, не меняя глобальный набор.

## Каталог навыков

### Собственные навыки Agent Stack

Встроены в оба автономных установщика. Не требуют загрузки upstream-репозиториев, Git, Node.js или дополнительных CLI для подключения. Каждый навык содержит тематические справочники и помощник для проверки актуальности.

#### Telegram Development

**`telegram-development`** · профиль `telegram`

[SKILL.md](skills/telegram-development/SKILL.md) · [Руководство](docs/telegram.md) · [Модули и источники](skills/telegram-development/references/)

- Bot API, SDK, webhook/update routing, inline, группы, каналы, Business и управление ботами; MTProto-интеграции.
- Rich Messages, нативный отклик `sendChatAction`, `sendMessageDraft` / `sendRichMessageDraft` с остановкой генерации, ephemeral replies, интерактивные HTML Widgets и Mini Apps: native UX, WebApp bridge, проверка `initData`, авторизация, возможности клиентов.
- Telegram Serverless / tgcloud, хостинг, задачи и cron; Stars, платежи, подписки и возвраты.
- `tg_api.py`: чтение актуальной официальной документации, обнаружение изменений версий и контрактов, поиск методов и типов, проверка метаданных SDK, полей и отдельных семантических ограничений payload (включая офлайн-режим), UTF-8/zlib-бюджета Widgets и эвристик профиля. Не отправляет сообщения и не запрашивает токены.

Telegram-специфика в одном навыке; визуальный дизайн, общий web QA, безопасность и CI остаются за соответствующими профилями. Новые функции проверяются на поддержку установленного SDK и целевого клиента, а не считаются доступными автоматически.

#### Homelab Infrastructure

**`homelab-infrastructure`** · профиль `homelab`

[SKILL.md](skills/homelab-infrastructure/SKILL.md) · [Руководство](docs/homelab.md) · [Модули и источники](skills/homelab-infrastructure/references/)

- Proxmox VE/PBS, KVM/QEMU/libvirt, LXC/OCI, VM, вложенная виртуализация, кластер, HA и миграция.
- Fedora/RHEL, Debian/Ubuntu, systemd; Docker Compose, Podman/Quadlet; выбор минимально достаточного слоя размещения.
- IPv4/IPv6, DNS, TLS/ACME, reverse proxy, идентификация; ZFS/Btrfs/LVM, резервное копирование, восстановление, мониторинг и IaC.
- `homelab_check.py`: read-only инвентаризация версий и CLI, сверка официальных docs и доступных стабильных релизов; проверка зависимостей и поддерживаемой архитектуры.

Не создаёт контейнеры, не меняет сеть и не устанавливает серверные агенты автоматически. Реальные операции выполняются через авторизованный CLI/API/SSH или существующий браузерный инструмент с проверкой целевого узла, плана, резервных копий и отката.

### Инженерный цикл и исследования

[Addy Osmani Agent Skills](https://github.com/addyosmani/agent-skills) · `core` — единственный основной workflow. Подключается только отобранный список, не весь upstream-плагин.

| Категория | Навыки |
|:---|:---|
| Идеи и требования | `interview-me`, `idea-refine`, `spec-driven-development`, `constraint-driven-development` |
| Планирование | `planning-and-task-breakdown` |
| Реализация и тестирование | `incremental-implementation`, `test-driven-development`, `api-and-interface-design` |
| Контекст и доказательства | `context-engineering`, `source-driven-development`, `doubt-driven-development` |
| Отладка и качество | `debugging-and-error-recovery`, `code-review-and-quality`, `code-simplification`, `security-and-hardening`, `performance-optimization` |
| Git, CI и релизы | `git-workflow-and-versioning`, `ci-cd-and-automation`, `deprecation-and-migration`, `shipping-and-launch` |
| Документация и эксплуатация | `documentation-and-adrs`, `observability-and-instrumentation` |

| Источник | Профиль / навык | Назначение |
|:---|:---|:---|
| [Everything Claude Code](https://github.com/affaan-m/ECC) | core · `search-first` | Поиск готовых решений и библиотек |
| [Context7](https://github.com/upstash/context7) | core · `find-docs` | Версионная документация API; опциональный CLI `ctx7` в research |
| [Last30Days](https://github.com/mvanhorn/last30days-skill) | research · `last30days` | Актуальные сигналы сообщества, не замена первоисточникам |

[Superpowers](https://github.com/obra/superpowers) — альтернативная инженерная методология, а не дополнительный обязательный слой: планирование, TDD, отладка и ревью уже закрыты Addy. Полный ECC, Compound Engineering и другие перекрывающиеся workflow-паки также не дублируются.

### Веб, дизайн и браузер

| Источник | Профиль / навык | Назначение |
|:---|:---|:---|
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | web · `vercel-react-best-practices`, `vercel-composition-patterns`, `web-design-guidelines` | React, композиция компонентов, веб-аудит; без привязки к Vercel hosting |
| [Agent Browser](https://github.com/vercel-labs/agent-browser) | web · `agent-browser` | Реальные браузерные проверки и диагностика; единый глобальный драйвер |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | design · `design-taste-frontend` | Визуальное направление сайтов и лендингов |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | design · `ui-ux-pro-max` | UX приложений, дашбордов, Mini Apps и дизайн-систем |

Один визуальный лидер под задачу. Не включены перекрывающиеся Addy `using-agent-skills`, `frontend-ui-engineering`, `browser-testing-with-devtools`, `accessibility-engineering`, не добавляются отдельные Playwright/DevTools MCP поверх глобального браузерного инструмента. [Impeccable](https://github.com/pbakaus/impeccable) — дополнительный CLI-аудит интерфейсов.

### Языки и мобильная разработка

| Источник | Профиль / навык | Назначение |
|:---|:---|:---|
| [Wshobson Agents](https://github.com/wshobson/agents) | bash · `bash-defensive-patterns`, `bats-testing-patterns`, `shellcheck-configuration` | Надёжные Shell-скрипты, тесты и статический анализ |
| [Astral Agent Plugins](https://github.com/astral-sh/agent-plugins) | python · `uv`, `ruff`, `ty` | Зависимости, линт/форматирование, типизация |
| [Google Android Skills](https://github.com/android/skills) | android · `android` | Официальный справочный пакет Android, выбор разделов по манифесту |
| [Kotlin Agent Skills](https://github.com/Kotlin/kotlin-agent-skills), [Compose Skill](https://github.com/Meet-Miyani/compose-skill), [Skydoves](https://github.com/skydoves/compose-performance-skills) | android · `kotlin`, `compose-kit`, `compose-performance` | Справочные пакеты Kotlin/Compose и производительности; не подключаются целиком в общий discovery |

### Безопасность и техническая документация

| Источник | Профиль / навык | Назначение |
|:---|:---|:---|
| [Trail of Bits Skills](https://github.com/trailofbits/skills) | security · `sharp-edges`, `agentic-actions-auditor`, `supply-chain-risk-auditor` | Опасные API, агентные CI-workflows, безопасность цепочки поставок |
| [Trail of Bits Insecure Defaults](https://github.com/trailofbits/skills) | security · `insecure-defaults` | Справочный корпус небезопасных значений/fail-open, без запуска чужого workflow |
| [Diagram Design](https://github.com/cathrynlavery/diagram-design) | docs · `diagram-design` | Сложные архитектурные схемы; Mermaid для простых редактируемых диаграмм |

## Инструменты CLI

**Это каталог опциональных инструментов, не список обязательных зависимостей.** При отсутствии конкретной утилиты сначала используйте уже доступные средства проекта.

| Профиль | CLI по необходимости |
|:---|:---|
| core | `rg`, `jq` |
| research | `ctx7` |
| web | `agent-browser` |
| design | `uipro`, `impeccable` |
| bash | `shellcheck`, `shfmt`, `bats` |
| python | `uv`, `ruff`, `ty` |
| docs | [Wirepulse](https://github.com/Rynia/wirepulse), `vhs`, `ffmpeg`, `gifsicle` |
| github | `git`, `gh`, `actionlint`, `zizmor`, `syft`, `gh attestation verify` |

`--with-tools` — явное разрешение на provisioning группы CLI выбранных профилей, а не необходимая часть установки навыков. Исключение: `design` требует готовый `uipro` для генерации своего навыка; если он отсутствует, сначала согласуйте установку или отложите профиль. Не запускайте браузерный smoke-тест, пока он не нужен. На macOS поддерживаются Homebrew и изолированный npm, на Linux — изолированный npm при наличии Node.js; системные инструменты Linux/Windows и npm CLI в Windows устанавливаются штатными способами вручную при необходимости.

## Ручная установка

<p align="center">
  <a href="install-agent-stack.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/installer.svg"><img src="docs/assets/installer-light.svg" alt="Открыть универсальный Python-установщик" width="46%"></picture></a>
  <a href="AGENTS.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/rules.svg"><img src="docs/assets/rules-light.svg" alt="Открыть общие правила агента" width="46%"></picture></a>
</p>

Скачайте [install-agent-stack.py](install-agent-stack.py) как raw-файл или используйте существующий checkout. Проверьте исходник. Для базовых правил и встроенных навыков нужен только Python 3.11+; Git/сеть — если выбраны внешние навыки. Агент устанавливается отдельно.

```bash
python3 install-agent-stack.py --list-profiles
python3 install-agent-stack.py --profile bash --plan
python3 install-agent-stack.py --profile bash
python3 install-agent-stack.py --profile bash --check
```

На Windows PowerShell используйте `py -3 install-agent-stack.py ...` либо `python install-agent-stack.py ...`. На POSIX-системах доступен также автономный [Bash-вариант](install-agent-stack.sh).

Примеры независимых профилей:

```bash
python3 install-agent-stack.py --profile minimal
python3 install-agent-stack.py --profile telegram --profile python
python3 install-agent-stack.py --profile homelab --profile bash
python3 install-agent-stack.py --profile core --profile web
```

Изолированный переносимый комплект (без изменения конфигов агента):

```bash
python3 install-agent-stack.py --profile telegram --export-dir ./agent-stack-export
```

Подключите `AGENTS.md`, `skills/` и при наличии `reference-packs/` нативным способом конкретного клиента; сохраняйте целые папки и относительные ресурсы. Не публикуйте локальный манифест и резервные копии. [Подробнее](docs/profiles.md).

| Команда | Действие |
|:---|:---|
| `--list-profiles` | Каталог без изменений |
| `--profile NAME --plan` | Выбранные навыки и отдельно необязательные CLI, без записей и загрузок |
| `--check` | Read-only аудит, не установка недостающих утилит |
| `--self-test` | Локальные проверки установщика без сети |
| `--update` | Явное обновление выбранных навыков |
| `--with-tools` | Явное разрешение на установку CLI выбранной группы |
| `--adopt-existing` | Замена конфликтующего одноимённого навыка с резервной копией |

## Как это работает

```mermaid
flowchart TD
    U["Задача пользователя"] --> A["AI-агент · AGENTS.md"]
    A --> Q{"Хватает текущих инструментов?"}
    Q -->|Да| V["Выполнение и проверка"]
    Q -->|Нет| P["Только нужные профили"]
    P --> S["Навыки и справочники"]
    S --> T["Недостающий CLI — только при необходимости и с разрешением"]
    T --> V
    V --> R["Проверенный результат"]
```

Codex и Antigravity используют общий каталог `~/.agents/skills/`; управляемые блоки правил — в `~/.codex/AGENTS.md` и `~/.gemini/AGENTS.md` (с учётом Codex override). Справочники и изолированный кэш размещаются в `~/.local/share/universal-agent-stack/`. Для других клиентов поддерживаются нативное подключение или экспорт; облачные интерфейсы зависят от их возможностей.

Установщик сохраняет существующие настройки; при явной смене профилей удаляются только неизменённые управляемые навыки с резервной копией, локально изменённые и неуправляемые остаются. Кэш CLI автоматически не удаляется. Пустые необязательные JSON и UTF-8 BOM поддерживаются, повреждённый непустой файл не переписывается. Git-ревизии выбираются с выдержкой не менее семи дней по умолчанию; SHA и версии npm сохраняются в манифесте. Выдержка не является проверкой подписи или гарантией безопасности.

Единый источник реализации — `install-agent-stack.py`; автономный Bash и встроенные навыки генерируются из канонических файлов. CI проверяет синхронизацию, тестовые сценарии на Linux, macOS и Windows, линт оболочки/CI. Полный запуск всех upstream-загрузок и на всех физических машинах не гарантируется.

## Документация

| Раздел | Что внутри |
|:---|:---|
| [Профили и переносимость](docs/profiles.md) | Установка, экспорт, диагностика конфигов, обновление |
| [Общие правила](AGENTS.md) | Единая инженерная методология, безопасность, авторизация и приватность |
| [Настройка агентов](docs/instructions.md) | Личные и проектные инструкции, разные клиенты |
| [Терминальные агенты](docs/macos.md) | macOS, Linux, Windows/WSL |
| [Облачные и веб-агенты](docs/web.md) | Codex Cloud, Antigravity, другие хосты |
| [Среды проекта](docs/environments.md) | SSH, VM, контейнеры, CI |
| [Git Doctor](docs/git-signing.md) | Git, SSH, подпись и проверка доступа |
| [Telegram Development](docs/telegram.md) | Bot API, Rich Messages, Mini Apps, Serverless |
| [Homelab Infrastructure](docs/homelab.md) | Гипервизоры, Linux, контейнеры, сети и восстановление |

**Лицензия:** собственные правила, код и навыки — [MIT](LICENSE). Upstream-компоненты сохраняют свои лицензии; указанные проекты не устанавливаются автоматически целиком.
