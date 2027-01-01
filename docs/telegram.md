# Разработка под Telegram

[Главная](../README.md) · [Навык](../skills/telegram-development/SKILL.md) · [Настройка агентов](instructions.md)

`telegram-development` — собственный переносимый Agent Skill. Telegram-специфика собрана в одном каталоге; инженерный цикл, визуальный дизайн, браузер, CI и общая безопасность остаются за соответствующими инструментами Agent Stack.

## Установка

На macOS/Linux/Windows установщик включает навык в общий управляемый каталог при выборе `--profile telegram` (Windows: `py -3`). В другом окружении скопируйте **всю папку** `skills/telegram-development/` в поддерживаемый вашим агентом каталог навыков или загрузите её как персональный skill в облачном интерфейсе. Не подключайте одновременно несколько конкурирующих Telegram-сборников. Существующие неуправляемые навыки установщик не удаляет.

Примеры запросов агенту: «Добавь AI-стриминг с sendMessageDraft, sendRichMessageDraft, кнопкой остановки и sendChatAction для групп», «Добавь Rich Messages с таблицей и fallback», «Спроектируй Mini App с проверкой initData», «Подготовь tgcloud-проект с SQLite, KV и cron, пока без деплоя», «Проверь Telegram payload и совместимость установленного SDK».

## Общая база ботов

Для нового бота или изменения кода проверьте источник общей библиотеки в правилах проекта и зависимостях. Если источник не указан, ищите `<owner>/telegram-core` у владельца исходного проекта. Подтвердите происхождение и поддержку нужного языка. Совпадения имени в реестре пакетов недостаточно.

- Из базы берите подключение к Bot API, заявки владельцу, меню, оформление сообщений и прогресс. Права выдавайте отдельно для каждого бота. Адрес API и секреты задавайте при развёртывании.
- Сравните установленную версию с последним совместимым стабильным релизом. Изучите миграции, обновите зависимость и lock-файл штатным инструментом проекта. Проверьте выдачу и отзыв доступа, повторное нажатие кнопки, резервный формат сообщения и выбор API. Укажите версии до и после обновления.
- Общие исправления выпускайте в базе. Обновляйте ботов отдельными PR с тестами и возможностью отката. Не копируйте исходники базы и не скачивайте текущую ветку при запуске.
- Если обязательная база недоступна, сохраните зафиксированную версию и сообщите о препятствии. Для независимого проекта без общей базы сохраните текущий стек.

## Проверка актуальности

Из корня Agent Stack (Python 3.10+ без сторонних пакетов):

```bash
python3 skills/telegram-development/scripts/tg_api.py check --surface all
python3 skills/telegram-development/scripts/tg_api.py lookup method sendChatAction
python3 skills/telegram-development/scripts/tg_api.py lookup method sendMessageDraft
python3 skills/telegram-development/scripts/tg_api.py lookup method sendRichMessageDraft
python3 skills/telegram-development/scripts/tg_api.py lookup method sendRichMessage
python3 skills/telegram-development/scripts/tg_api.py lookup type InputRichMessage
python3 skills/telegram-development/scripts/tg_api.py doc widgets
python3 skills/telegram-development/scripts/tg_api.py doc formatting
python3 skills/telegram-development/scripts/tg_api.py doc payments
python3 skills/telegram-development/scripts/tg_api.py project --root .
```

В Windows вместо `python3` можно использовать `py -3`. Установленный навык содержит тот же скрипт. `project` показывает найденные версии из локальных метаданных Node и текущего интерпретатора Python, отдельно от объявленных зависимостей. Используйте интерпретатор проекта; для монорепозитория проверьте нужный пакет. Наличие конкретного символа агент дополнительно проверяет в установленной библиотеке.

`check` читает официальные Markdown-документы, выводит обнаруженные версии, даты, SHA-256 содержимого и совпадение с базовой версией. По умолчанию новая версия или дата изменения документации — информационный результат; `--strict-baseline` возвращает код 3 при расхождении с обзорной версией или датой. Код 2 означает, что проверка не завершена. При недоступной сети нужно проверить официальную документацию другим разрешённым способом, а не считать снимок актуальным.

Для синтетического JSON:

```json
{"chat_id": 1, "rich_message": {"markdown": "# Example"}}
```

```bash
python3 skills/telegram-development/scripts/tg_api.py validate method sendRichMessage --payload payload.json
```

Проверяются верхнеуровневые поля из текущей официальной таблицы и отдельные семантические ограничения, в том числе chat action, draft, Rich Messages, ephemeral и Widgets. `--chat-type` задаёт известный контекст чата; права, вложенная схема, реальный клиент и доставка не проверяются. `--offline` запускает только встроенные проверенные ограничения и честно помечает отсутствие сверки с актуальной таблицей. Неподдерживаемая офлайн-проверка завершается кодом 2.

Коды: 0 — проверенные ограничения не нарушены; 1 — найдено нарушение; 2 — проверка не завершена; 3 — обнаружен дрейф при strict-baseline. Инструмент не отправляет сообщения, не читает токены, не выводит значения полей payload, не устанавливает пакеты и не выполняет `push` / `migrate`.

## Нативный отклик и потоковые ответы

- Быстрая операция: сразу ответ; заметное ожидание в допустимом чате: `sendChatAction` (typing/upload и другие действия), ограниченный heartbeat до завершения.
- Приватный чат бота: `sendMessageDraft` для текста либо `sendRichMessageDraft` для структурированного ответа. Используйте один draft_id, обработайте остановку и отправьте итоговое сообщение отдельно; thinking-блок нельзя оставлять в истории.
- В группах и Business применяйте подходящий chat action; в каналах и channel DMs этот метод запрещён. Для персональных групповых ответов рассмотрите ephemeral messages. Контексты, условия, исключения и примеры — в [messaging.md](../skills/telegram-development/references/messaging.md).

```bash
python3 skills/telegram-development/scripts/tg_api.py validate method sendMessageDraft --payload draft.json --chat-type private --offline
python3 skills/telegram-development/scripts/tg_api.py widget-check --html widget.html --strict-profile
```

Widget-проверка учитывает UTF-8, zlib уровня 9 и ограничения chat_data/public_data (файлы точных строк через `--chat-data` / `--public-data`). Статическая эвристика профиля выявляет распространённые неподдерживаемые конструкции, но не гарантирует безопасность или совместимость с клиентом.

## Обновление собственной реализации

Проверьте свежие первоисточники, измените канонический каталог навыка, затем выполните:

```bash
python3 scripts/embed-installer.py
python3 scripts/embed-installer.py --check
bash install-agent-stack.sh --self-test
python3 install-agent-stack.py --self-test
python3 -m unittest discover -s tests
```

CI не требует токенов или доступа к Telegram для тестов помощника: используются синтетические документы и payload. Проверка живой документации выполняется агентом при Telegram-задаче. В будущем новые методы подтверждаются динамически, но изменение платформы не переписывает и не публикует инструкции автоматически.
