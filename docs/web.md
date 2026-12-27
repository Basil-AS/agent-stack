# Веб-версии и персонализация

[Главная](../README.md) · [Терминал macOS](macos.md) · [Окружение проекта](environments.md)

Скопируйте [короткий шаблон предпочтений](examples/personal-instructions.md) в настройки нужного сервиса. Для языка и формата ответа подходят настройки аккаунта. Команды сборки и соглашения репозитория храните в проекте. Сетевой доступ и секреты задавайте отдельно в настройках окружения. См. [карту инструкций](instructions.md) и [подпись коммитов в облаке](git-signing.md#2-выберите-способ-подписи).

## Antigravity Web

1. Откройте [Antigravity](https://antigravity.google.com/) и выберите **Remote Conversations**, если хотите работать в облаке. При выборе компьютера через **Remote Control** выполняются команды подключённой машины, где действуют её локальные правила.
2. Для облака возьмите папку [my-github-rules](examples/my-github-rules/) из клона или ZIP-архива репозитория и один раз загрузите её через **Plugins → Skills → Add Skill**. В новом облачном разговоре проверьте, что `/my-github-rules` предлагается в списке команд.
3. Для нового проекта создайте **Remote**-проект и подключите нужный GitHub-репозиторий. Запустите встроенный `/env-setup` по [стартовому запросу](environments.md#стартовый-запрос). Для персональной настройки выберите **Project-scoped setup script**. Сохранение в `.agents/environment.json` подходит для общей настройки команды через PR.
4. При необходимости постоянных облачных правил, действующих в каждом разговоре, сохраните короткий вариант в `~/.gemini/AGENTS.md` внутри удалённой среды. Загруженный навык вызывается для конкретной задачи. Локальная папка навыка на компьютере сама по себе в облаке не появляется. Для Telegram загрузите отдельно [telegram-development](../skills/telegram-development/) из Agent Stack; он не требует установки других Telegram-навыков.

Источники: [Remote Agents, среда и навыки](https://antigravity.google/docs/remote-agents/) · [Remote Control](https://antigravity.google/docs/learn/working-remotely/).

## Codex в облаке

1. В [ChatGPT](https://chatgpt.com/) начните чат с **Work in → Cloud**. Для репозитория подключите GitHub или GitLab согласно доступу рабочего пространства.
2. Для разовой задачи выберите доступное окружение по умолчанию. Для повторного использования выберите **Select environment → Create environment**. Укажите репозиторий, подготовьте зависимости, проверьте сборку и тесты, затем опубликуйте окружение с подходящим уровнем доступа.
3. Для правил самого репозитория используйте его `AGENTS.md`. Личные предпочтения для задачи укажите в стартовом сообщении. Проверьте доступность нужных навыков непосредственно в облачном чате.
4. Запустите новую задачу на подготовленном окружении и попросите выполнить одну проверочную команду проекта. Убедитесь, что она работала в среде задачи, а не только в диалоге настройки.

Если в аккаунте открыт [Codex Cloud (Legacy)](https://chatgpt.com/codex), используйте его настройки окружения и setup script. В Legacy скрипт запускается в отдельной Bash-сессии, поэтому обычный `export` в нём не меняет окружение этапа агента. [Codex Cloud](https://learn.chatgpt.com/docs/cloud) · [Облачные окружения](https://learn.chatgpt.com/docs/environments/cloud-environments) · [Codex Cloud Legacy](https://learn.chatgpt.com/docs/environments/cloud-environment).

## ChatGPT

1. В **Настройки → Персонализация → Пользовательские инструкции** сохраните короткие предпочтения. Если интерфейс показывает отдельные инструкции для ChatGPT, выберите их.
2. Для изолированного контекста создайте **Проект** и добавьте инструкции в его настройках. Они применяются внутри проекта и имеют приоритет над глобальными пользовательскими инструкциями. Память управляется отдельно.
3. Откройте новый чат в нужной области и проверьте язык и формат ответа на нейтральном запросе.

Источники: [Пользовательские инструкции](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) · [Проекты в ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

## Gemini

1. Откройте [Gemini](https://gemini.google.com/). Если настройка доступна, в **Настройки и помощь → Personal Intelligence → Instructions for Gemini** добавьте предпочтения аккаунта.
2. Для отдельной роли создайте **Gem** через **Настройки → Gems → New Gem**, добавьте инструкции, проверьте предпросмотр и сохраните. У Gem собственные инструкции, поэтому нужные предпочтения добавьте в него явно.
3. Если настройка аккаунта недоступна, вставьте шаблон первым сообщением чата или добавьте его в свой Gem, если создание Gems доступно.

Источники: [Инструкции для Gemini](https://support.google.com/gemini/answer/16598625?co=GENIE.Platform%3DDesktop&hl=en) · [Как создать Gem](https://support.google.com/gemini/answer/15235603?hl=en-GB).

## Claude и другие агенты

| Сервис | Где хранить инструкции |
|:---|:---|
| Claude Web | **Settings → Your Claude → Instructions** для аккаунта. **Project instructions** для отдельного проекта. [Справка Claude](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features) |
| GitHub Copilot | Персональные инструкции в настройках GitHub, если они доступны. Общие правила репозитория в `.github/copilot-instructions.md`, правила по путям в `.github/instructions/`. Поддержку проверяйте для конкретного клиента. [Справочник Copilot](https://docs.github.com/en/copilot/reference/customization-cheat-sheet) |
| Cursor | User Rules в настройках Cursor, правила проекта в `.cursor/rules/`. [Рекомендации Cursor](https://cursor.com/blog/agent-best-practices) |
| OpenCode | `~/.config/opencode/AGENTS.md` для пользователя и `AGENTS.md` в проекте. [Документация OpenCode](https://opencode.ai/docs/instructions) |
| Gemini CLI, существующая установка | `~/.gemini/GEMINI.md` и проектный `GEMINI.md`. Проверьте `/memory show`. При совместной установке с Antigravity учтите, что Antigravity тоже умеет читать `GEMINI.md`. Для новой установки Google направляет пользователей Gemini CLI в Antigravity. [Контекст Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) · [Переход](https://geminicli.com/) |

Если пункт меню отсутствует, проверьте тип аккаунта, права и режим работы. Для быстрой проверки отправьте короткий запрос в новый чат и сравните результат с вашими настройками. Для инженерного агента дополнительно проверьте наличие проектных правил и инструмента сборки.
