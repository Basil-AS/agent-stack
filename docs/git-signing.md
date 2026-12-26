# Git и GitHub — доступ и подпись коммитов

[Главная](../README.md) · [Терминал](macos.md) · [Инструкции агентов](instructions.md) · [Окружение](environments.md)

## 1. Проверьте текущую среду

Запустите из клона Agent Stack. В `--repo` укажите рабочий каталог нужного проекта. Проверяйте из того же терминала, WSL, SSH или контейнера, в котором будет запускаться агент.

```bash
python3 scripts/git-doctor.py --repo /path/to/project
python3 scripts/git-doctor.py --repo /path/to/project --github --probe
```

В Windows PowerShell используйте `py -3 scripts/git-doctor.py --repo .`, а для Bash-команд ниже откройте Git Bash либо настройте отдельное окружение в WSL. Диагностика требует Python 3.9+ и Git, для SSH-проверок — OpenSSH. SSH-подпись Git требует Git 2.34+ и `ssh-keygen` с поддержкой `-Y`.

Первый запуск показывает действующий формат подписи, видимые ключи, настройки проверки и транспорт для `origin`. `--github` отдельно проверяет доступ через API и SSH, а также совпадение видимых публичных ключей с ключами подписи аккаунта. `--probe` создаёт и проверяет подпись пустого объекта Git во временном репозитории. Используйте пробу в доверенном каталоге, поскольку она запускает настроенный подписант. Проба возвращает ненулевой код, если подпись создать не удалось. Результат проверки доверия выводится отдельно. Диагностика не печатает ключи, имена аккаунтов и пути, не меняет настройки и не отправляет коммиты.

### Быстрые ручные проверки

```bash
git --version
gh --version
gh auth status --hostname github.com
ssh-add -l
ssh -T git@github.com
```

- GitHub отвечает приветствием с аккаунтом и завершает `ssh -T` с кодом **1** при успешной аутентификации. При первом подключении сверьте отпечаток хоста с [официальной страницей GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints). При отсутствии ключей в `ssh-agent` Git или SSH всё равно могут работать с доступным локальным ключом.
- `gh auth status` проверяет сессию GitHub CLI. Для нового входа используйте `gh auth login --hostname github.com`. Для HTTPS Git можно настроить штатный credential helper командой `gh auth setup-git --hostname github.com`. Для SSH Git используйте SSH-адрес репозитория и существующую конфигурацию OpenSSH.
- Сверьте аккаунты из `gh auth status` и приветствия SSH. Успешный SSH-вход проверяет доступ к GitHub, но регистрация ключа подписи — отдельная операция. HTTPS push совместим с SSH-подписью.

## 2. Выберите способ подписи

| Что уже есть | Рекомендуемый путь |
|:---|:---|
| Рабочий SSH-, OpenPGP- или X.509-подписант | Сохраните действующую схему. Прогоните пробу в окружении агента. |
| Требование организации или аппаратный ключ | Используйте утверждённый метод. Проверьте доступ к агенту, токену или штатному удалённому подписанту. Подтверждение на устройстве выполняет владелец. |
| Собственный SSH-ключ и свободный выбор | Для GitHub обычно проще SSH. Если ключ уже зарегистрирован как **Signing Key**, проверьте его первым. Из нескольких ключей выберите свой по ожидаемому аккаунту и отпечатку. При необходимости заведите отдельный ключ для подписи по правилам организации. |
| Только учётные данные `gh`, HTTPS или ключ развёртывания | Подтвердите личную подпись отдельно. В облаке используйте поддерживаемый сервис подписи или завершите коммит на доверенной машине. |

## 3. Настройте SSH-подпись при необходимости

Используйте существующий проверенный ключ. В примере замените имя файла на своё. Приватный ключ остаётся на доверенной машине. Для аппаратного ключа или отдельного SSH-агента указывайте путь к публичному ключу и убедитесь, что агент может подписать им.

```bash
signing_pub="$HOME/.ssh/id_ed25519.pub"
ssh-keygen -lf "$signing_pub"
# Выполните, если для этого публичного ключа ещё нет записи Signing Key:
gh ssh-key add "$signing_pub" --type signing --title "Git commit signing"
```

При запросе дополнительных прав завершите штатное подтверждение GitHub. Проверьте тип ключа в GitHub **Settings → SSH and GPG keys** или с помощью диагностики. Если ключ применяется и для SSH-доступа, у него есть отдельная запись **Authentication Key**.

Для одного проекта замените `--global` на `--local` во всех командах настройки и запустите их внутри этого проекта. Глобальный вариант действует для пользователя, под которым работает Git. Перед переключением сохраните прежние значения, если настройки уже были.

```bash
git config --global gpg.format ssh
git config --global user.signingkey "$signing_pub"
git config --global commit.gpgsign true
```

Если публичный путь требует SSH-агента, загрузите выбранный ключ штатной командой `ssh-add` или через используемый менеджер ключей. Для обычного ключа на диске Git также поддерживает путь непосредственно к приватному файлу в `user.signingkey`. На macOS для ключа с паролем можно использовать системный `ssh-add --apple-use-keychain`, если это соответствует вашей настройке. При соседних установках Git и OpenSSH убедитесь, что Git использует тот же агент, который виден из вашей оболочки.

Для локального доверия добавьте запись в файл allowed signers по формату `ПОЧТА ТИП_КЛЮЧА ПУБЛИЧНАЯ_ЧАСТЬ` и задайте его путь. Пример добавляет запись для выбранного ключа, сохраняя содержимое файла. Используйте только ключи, владельцев которых доверенно проверили.

```bash
signers_dir="${XDG_CONFIG_HOME:-$HOME/.config}/git"
signers_file="$signers_dir/allowed_signers"
signer="$(git config --get user.email)"
public_part="$(awk 'NR == 1 {print $1, $2}' "$signing_pub")"
if [ -n "$signer" ] && [ -n "$public_part" ]; then
  mkdir -p "$signers_dir"
  entry="$signer $public_part"
  if [ ! -f "$signers_file" ] || ! grep -Fxq -- "$entry" "$signers_file"; then
    printf '%s\n' "$entry" >> "$signers_file"
  fi
  git config --global gpg.ssh.allowedSignersFile "$signers_file"
fi
```

Для отдельных рабочих аккаунтов используйте область репозитория или глобальный `includeIf` для каталога рабочих клонов. Набор публичных ключей для локальной проверки можно вести в разных файлах по областям доверия.

## 4. Подтвердите результат

```bash
python3 /path/to/agent-stack/scripts/git-doctor.py --github --probe
git verify-commit HEAD
git log -1 --format=%B | git interpret-trailers --parse
```

`git verify-commit HEAD` проверяет уже существующий коммит. После обычного push откройте точный коммит в GitHub и проверьте **Verified** либо выполните:

```bash
gh api "repos/OWNER/REPO/commits/$(git rev-parse HEAD)" \
  --jq '.commit.verification | {verified, reason}'
```

Если локальная подпись работает, а GitHub показывает `Unverified`, проверьте учётную запись, регистрацию ключа как **Signing Key** и почту коммитера в аккаунте. Если GitHub подтверждает подпись, а локальная проверка SSH её не доверяет, проверьте allowed signers. Если авторство или подпись обязательны, дождитесь доступа к нужному ключу. Для имён модели и соавтора см. [атрибуцию коммитов](environments.md#атрибуция-коммитов).

[Настройка ключа Git](https://docs.github.com/en/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key) · [Проверка SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection) · [Ключи в gh](https://cli.github.com/manual/gh_ssh-key_add) · [Области конфигурации Git](https://git-scm.com/docs/git-config).
