# Astra Linux SE 1.8 — hardening по приказу ФСТЭК России №117

[![Astra Linux SE 1.8](https://img.shields.io/badge/Astra%20Linux-SE%201.8-1f6feb)](https://wiki.astralinux.ru/pages/viewpage.action?pageId=471538657)
[![Ansible Core](https://img.shields.io/badge/Ansible%20Core-%E2%89%A5%202.15-24292f)](https://docs.ansible.com/)
[![Приказ ФСТЭК](https://img.shields.io/badge/%D0%9F%D1%80%D0%B8%D0%BA%D0%B0%D0%B7%20%D0%A4%D0%A1%D0%A2%D0%AD%D0%9A-%E2%84%96%20117-a40e26)](https://wiki.astralinux.ru/pages/viewpage.action?pageId=471538657)
[![Ansible Lint](https://img.shields.io/badge/ansible--lint-production%20passed-2cbe4e)](https://ansible-lint.readthedocs.io/)

Ansible-проект для автоматизации настроек безопасности Astra Linux Special Edition 1.8 на основе официальной таблицы [«Возможности выполнения требований приказа ФСТЭК России №117 средствами ОС СН Astra Linux SE 1.8»](https://wiki.astralinux.ru/pages/viewpage.action?pageId=471538657).

Проект охватывает **48 мер**, для которых в таблице указана поддержка хотя бы на одном уровне защищённости Astra Linux. Остальные **48 мер** отмечены «−» и требуют внешних или организационных средств. Они не подменяются неподдерживаемыми настройками ОС.

Полное соответствие мер, задач и причин исключения приведено в [матрице покрытия](docs/coverage.csv). Официальный источник использован по состоянию на **16.12.2026**.

> [!WARNING]
> Проект автоматизирует технические механизмы, но не является самостоятельным свидетельством соответствия приказу №117. Итоговые параметры должны определяться моделью угроз, классом защищённости ИС, организационно-распорядительными документами и эксплуатационной документацией на установленное обновление Astra Linux.
>
> Перед применением на производственных системах обязательны резервное копирование, аварийный локальный доступ и проверка на стенде.

## Содержание

- [Возможности](#возможности)
- [Как работает проект](#как-работает-проект)
- [Структура репозитория](#структура-репозитория)
- [Требования](#требования)
- [Установка](#установка)
- [Настройка inventory](#настройка-inventory)
- [Быстрый старт](#быстрый-старт)
- [Профили применения](#профили-применения)
- [Основные параметры](#основные-параметры)
- [Примеры настройки](#примеры-настройки)
- [Виртуализация KVM/libvirt](#виртуализация-kvmlibvirt)
- [Контейнеры Docker и Podman](#контейнеры-docker-и-podman)
- [Почтовые службы](#почтовые-службы)
- [Мониторинг Zabbix](#мониторинг-zabbix)
- [Запуск по тегам](#запуск-по-тегам)
- [Проверка результата](#проверка-результата)
- [Резервные копии и откат](#резервные-копии-и-откат)
- [Диагностика и типовые ошибки](#диагностика-и-типовые-ошибки)
- [Ограничения](#ограничения)
- [Проверка качества проекта](#проверка-качества-проекта)
- [Рекомендации для разработчиков](#рекомендации-для-разработчиков)
- [FAQ](#faq)
- [Источники](#источники)

## Возможности

| Область | Реализуемые настройки | Основной тег |
|---|---|---|
| Идентификация и аутентификация | PAM, локальные УЗ, сложность и история паролей, сроки действия, правила СКПУ | `iaf` |
| Управление доступом | `pam_faillock`, `pam_lastlog`, `faillog`, `maxlogins`, МКЦ, МРД, роли пользователей | `upd` |
| Регистрация событий | `auditd`, постоянные правила, защита журналов, реакции на сбои, `syslog-ng-mod-astra` | `rsb` |
| Синхронизация времени | `systemd-timesyncd` или `chrony`, основные и резервные NTP-серверы | `rsb` |
| Контроль целостности | ЗПС, AFICK, расписание проверки, автоматические тесты СЗИ при наличии инструмента | `integrity` |
| Ограничение программной среды | `astra-nochmodx-lock`, блокировки интерпретаторов, Киоск-2 | `software_control` |
| Мобильные устройства | Наследование ИАФ/УПД/РСБ, Киоск-2, отключение беспроводных интерфейсов | `zmu` |
| Виртуализация | `astra-kvm-secure`, целостность libvirt и образов, роли, пулы, резервное копирование, IOMMU | `zsv` |
| Контейнеризация | Docker/Podman, rootless, изоляция, AFICK, OpenSCAP/OVAL, резервное копирование | `zko` |
| Электронная почта | Exim4/Dovecot, запрет VRFY/EXPN, удаление заголовков, скрытие версий | `zep` |
| Мониторинг | Zabbix Agent для подключения к существующему серверу | `zoo`, `monitoring` |

Некоторые меры являются **наследуемыми**. Например, ЗКУ.1, ЗКУ.4, ЗМУ.1–3 и ЗМУ.9 используют общие настройки ИАФ, УПД, РСБ и контроля целостности, а не отдельные дублирующие задачи.

### Что намеренно не автоматизируется

- сертифицированные СДЗ, СКЗИ, АВЗ, МСЭ, СОВ и SIEM;
- организационные мероприятия и разработка локальной политики безопасности;
- централизованное развёртывание FreeIPA/ALD Pro и доменных парольных политик;
- развёртывание центрального Zabbix-сервера, Apache и СУБД;
- автоматический выбор устройств, профилей Киоск-2 и мандатных атрибутов;
- подписание неизвестных образов контейнеров и файлов;
- автоматическая перезагрузка и автоматический откат всей системы.

## Как работает проект

```text
Управляющий узел с Ansible
            |
            | SSH + sudo
            v
+-----------------------------------------------------------+
| Astra Linux SE 1.8                                        |
|                                                           |
|  1. Проверка версии ОС и согласованности параметров       |
|  2. Резервное копирование текущих конфигураций            |
|  3. Установка штатных пакетов                             |
|  4. Базовые настройки ИАФ / УПД / РСБ                     |
|  5. PARSEC, AFICK и ограничение программной среды         |
|  6. Опциональные профили: KVM / контейнеры / почта        |
|  7. Настройка Zabbix Agent                                |
|  8. Запуск обработчиков и проверка служб                  |
+-----------------------------------------------------------+
```

Роль использует только модули `ansible.builtin`; внешние коллекции Ansible не требуются.

### Принципы реализации

- **Идемпотентность:** повторный запуск не должен повторно изменять уже применённую конфигурацию.
- **Безопасные значения по умолчанию:** потенциально блокирующие механизмы отключены.
- **Явное подтверждение риска:** для таких механизмов требуется `astra117_allow_disruptive=true`.
- **Минимальное вмешательство:** существующая ЕПП, доменная аутентификация и незаданные правила не удаляются.
- **Совместимость правил аудита:** перед записью `90-astra117.rules` роль читает и символические ссылки на штатные правила, исключает дубли watch- и syscall-правил ОС, а при наличии профиля SE устраняет конфликтующую базовую ссылку `astra-syslog.rules`. Глобальные `-D`, `-b`, `-f` в локальном файле не переопределяются.
- **Никаких скрытых перезагрузок:** перезагрузка выполняется оператором после проверки.
- **Проверяемость:** отдельный playbook `verify.yml` контролирует основные файлы, службы и механизмы.

## Структура репозитория

```text
.
├── ansible.cfg
├── requirements.yml
├── inventory
│   ├── hosts.yml
│   └── group_vars
│       └── all.yml
├── playbooks
│   ├── site.yml
│   └── verify.yml
├── examples
│   ├── all-capabilities.yml
│   ├── containers.yml
│   ├── events.yml
│   └── virtualization.yml
├── docs
│   └── coverage.csv
└── roles
    └── astra117
        ├── defaults
        │   └── main.yml
        ├── files
        │   └── manage_vm_iommu.py
        ├── handlers
        │   └── main.yml
        ├── meta
        │   └── main.yml
        ├── tasks
        │   ├── main.yml
        │   ├── preflight.yml
        │   ├── backup.yml
        │   ├── packages.yml
        │   ├── identity_access.yml
        │   ├── auditing.yml
        │   ├── integrity.yml
        │   ├── mobile.yml
        │   ├── virtualization.yml
        │   ├── containers.yml
        │   ├── mail.yml
        │   ├── monitoring.yml
        │   └── verify.yml
        └── templates
```

## Требования

### Управляющий узел

- Linux, macOS или WSL с возможностью запуска Ansible;
- Ansible Core **2.15 или новее**;
- SSH-доступ к целевым узлам;
- сетевой доступ к репозиторию проекта и целевым машинам.

Проверить версию:

```bash
ansible --version
```

### Целевые узлы

- Astra Linux Special Edition РУСБ.10015-01, очередное обновление **1.8**;
- Python для модулей Ansible;
- SSH-сервер;
- пользователь с правами `sudo`;
- официальный настроенный репозиторий Astra Linux, если `astra117_manage_packages=true`;
- достаточное место для журналов, резервных копий и устанавливаемых пакетов.

### Обязательные условия для безопасного запуска

- резервная копия системы или снимок ВМ;
- локальная консоль, BMC/IPMI либо иной аварийный доступ;
- отдельная тестовая машина с аналогичным прикладным ПО;
- возможность проверить вход пользователя и работу критичных сервисов после применения.

## Установка

### Вариант 1. Git

Замените URL на адрес своего репозитория:

```bash
git clone https://github.com/ORGANIZATION/astra117-ansible.git
cd astra117-ansible
```

### Вариант 2. Архив

```bash
unzip Astra_Linux_1.8_Приказ_117_Ansible.zip
cd astra117-ansible
```

Внешние зависимости Ansible загружать не требуется. Файл `requirements.yml` намеренно не содержит сторонних коллекций.

## Настройка inventory

Откройте [`inventory/hosts.yml`](inventory/hosts.yml) и укажите реальные узлы. Пример с разделением ролей:

```yaml
---
all:
  children:
    astra_endpoints:
      hosts:
        workstation01:
          ansible_host: 192.168.10.21
          ansible_user: admin
        server01:
          ansible_host: 192.168.10.22
          ansible_user: admin

    astra_virtualization:
      hosts:
        kvm01:
          ansible_host: 192.168.10.31
          ansible_user: admin

    astra_containers:
      hosts:
        container01:
          ansible_host: 192.168.10.41
          ansible_user: admin

    astra_mail:
      hosts:
        mail01:
          ansible_host: 192.168.10.51
          ansible_user: admin
```

Один узел может входить в несколько групп, если это действительно необходимо. На практике виртуализацию, контейнеры и почту лучше разносить по разным машинам.

### Общие переменные

Общий профиль задаётся в [`inventory/group_vars/all.yml`](inventory/group_vars/all.yml):

```yaml
---
astra117_profile: enhanced

astra117_virtualization_enable: false
astra117_containers_enable: false
astra117_mail_enable: false
astra117_zabbix_agent_enable: false
```

Для специализированных групп можно создать отдельные файлы:

```text
inventory/group_vars/astra_virtualization.yml
inventory/group_vars/astra_containers.yml
inventory/group_vars/astra_mail.yml
```

Тогда профили будут включаться автоматически только для соответствующих групп.

### SSH и sudo

Рекомендуется использовать SSH-ключи. Не храните пароли и секреты в inventory или Git.

Проверка подключения:

```bash
ansible-inventory --graph
ansible all -m ping -K
```

- `-k` — запросить SSH-пароль;
- `-K` — запросить пароль `sudo`;
- `--ask-vault-pass` — использовать зашифрованные Ansible Vault переменные, если они применяются.

Если SSH работает по ключу, а `sudo` не требует пароль, опции `-k` и `-K` не нужны.

## Быстрый старт

### Шаг 1. Проверьте один узел без изменений

```bash
ansible-playbook playbooks/site.yml \
  --limit workstation01 \
  --check --diff -K
```

Режим `--check` не применяет изменения, а `--diff` показывает предполагаемые отличия конфигурационных файлов. Некоторые зависящие от текущего состояния ОС операции могут быть пропущены в check mode, поэтому стендовый реальный запуск всё равно обязателен.

### Шаг 2. Изучите diff

Обратите особое внимание на:

- `/etc/pam.d/common-auth`;
- `/etc/pam.d/common-password`;
- `/etc/login.defs`;
- `/etc/default/useradd`;
- `/etc/security/limits.d/90-astra117.conf`;
- `/etc/audit/auditd.conf`;
- `/etc/audit/rules.d/90-astra117.rules`;
- `/usr/share/fly-wm/theme.master/themerc`.

Убедитесь, что параметры соответствуют политике вашей ИС и не конфликтуют с доменной аутентификацией.

### Шаг 3. Примените базовый профиль

```bash
ansible-playbook playbooks/site.yml \
  --limit workstation01 \
  --diff -K
```

При реальном запуске исходные файлы копируются на целевом узле в:

```text
/var/backups/astra117/<метка_времени>/
```

### Шаг 4. Проверьте результат

```bash
ansible-playbook playbooks/verify.yml \
  --limit workstation01 -K
```

### Шаг 5. Проверьте систему вручную

- войдите по SSH под обычным пользователем и администратором;
- проверьте `sudo`;
- запустите критичные приложения;
- проверьте блокировку после нескольких неверных паролей на тестовой УЗ;
- проверьте графическую блокировку Fly, если установлен рабочий стол;
- убедитесь, что службы аудита и времени работают;
- просмотрите системные журналы на наличие ошибок.

Только после этого повторяйте запуск на остальных узлах:

```bash
ansible-playbook playbooks/site.yml --diff -K
```

## Профили применения

| Профиль | Назначение | Как включить |
|---|---|---|
| Базовый | ИАФ, УПД, РСБ, время, AFICK, Fly | Используется по умолчанию |
| Максимальный PARSEC | МКЦ, МРД, ЗПС и другие ограничения | `examples/all-capabilities.yml` после адаптации |
| Виртуализация | Защищённый KVM/libvirt | `astra117_virtualization_enable=true` или `examples/virtualization.yml` |
| Контейнеры | Docker/Podman и OVAL | `astra117_containers_enable=true` или `examples/containers.yml` |
| Почта | Exim4/Dovecot | `astra117_mail_enable=true` |
| Мониторинг | Zabbix Agent | `astra117_zabbix_agent_enable=true` |

### Полный профиль после стенда

Файл [`examples/all-capabilities.yml`](examples/all-capabilities.yml) демонстрирует включение всех технических профилей. Он **не является универсальной рекомендацией для каждого узла**.

Перед использованием:

1. выберите `astra117_profile: enhanced` или `maximum`;
2. удалите профили несуществующих служб;
3. укажите реальные адреса, пользователей и ВМ;
4. проверьте готовность прикладного ПО к МКЦ/МРД/ЗПС;
5. подготовьте профили Киоск-2;
6. убедитесь в наличии аварийного доступа.

Сначала выполните:

```bash
ansible-playbook playbooks/site.yml \
  --limit workstation01 \
  -e @examples/all-capabilities.yml \
  --check --diff -K
```

После анализа и стендовой проверки повторите без `--check`.

### Потенциально блокирующие настройки

| Настройка | Возможное следствие | Что проверить заранее |
|---|---|---|
| `astra117_mic_enable` | Меняется контроль целостности субъектов и объектов | Метки целостности, права администратора, работа ПО |
| `astra117_mac_enable` | Включается мандатное управление доступом | Профиль `maximum`, классификационные метки, модель доступа |
| `astra117_digsig_enable` | Неподписанные или изменённые ELF-файлы могут не запускаться | Подписи системных и прикладных файлов, доверенные репозитории |
| `astra117_nochmodx_enable` | Пользователи не смогут устанавливать бит исполнения | Сценарии развёртывания и пользовательские приложения |
| `astra117_interpreters_lock_enable` | Блокируются интерпретаторы, кроме bash | Python/Perl и другое прикладное ПО пользователей |
| `astra117_bash_lock_enable` | Может нарушить работу пользовательских shell-сценариев | Сценарии, профили пользователей, автоматизация |
| `astra117_kiosk2_enforce` | Возможен запрет необходимых приложений | Полные пользовательские и системные профили |
| `astra117_secdel_enable` | Очистка освобождаемых блоков ФС влияет на операции записи | Поддерживаемые ФС, нагрузка, производительность |
| `astra117_swapwiper_enable` | Очистка swap при завершении работы | Наличие swap и допустимое время выключения |
| `astra117_iommu_enable` | Изменяются GRUB и XML указанных ВМ | CPU/UEFI, Intel VT-d или AMD-Vi, `virt-host-validate` |
| `astra117_wireless_disable` | Отключаются Wi-Fi и другие радиоинтерфейсы | Наличие проводного или консольного доступа |
| `astra117_oval_allow_run_without_db=false` | Контейнер без подходящего OVAL-описания не запускается | Наличие OVAL для всех разрешённых образов |
| `astra117_audit_immutable` | Правила аудита нельзя изменить до перезагрузки | Итоговый состав правил и успешная загрузка auditd |

## Основные параметры

Полный список находится в [`roles/astra117/defaults/main.yml`](roles/astra117/defaults/main.yml). Переопределяйте значения в inventory, а не редактируйте defaults роли без необходимости.

### Общие параметры

| Переменная | По умолчанию | Назначение |
|---|---:|---|
| `astra117_profile` | `enhanced` | Уровень: `enhanced` или `maximum` |
| `astra117_allow_disruptive` | `false` | Подтверждение потенциально блокирующих настроек |
| `astra117_manage_packages` | `true` | Установка необходимых пакетов через APT |
| `astra117_backup_dir` | `/var/backups/astra117` | Каталог резервных копий |
| `astra117_pam_manage` | `true` | Управление PAM и парольной политикой |
| `astra117_audit_manage` | `true` | Управление auditd и постоянными правилами |
| `astra117_afick_manage` | `true` | Добавление объектов контроля AFICK |
| `astra117_fly_lock_manage` | `true` | Настройка блокировки Fly при наличии темы |

### Пароли и блокировки

| Переменная | По умолчанию | Назначение |
|---|---:|---|
| `astra117_password_minlen` | `12` | Минимальная длина пароля |
| `astra117_password_retry` | `3` | Число попыток ввода нового пароля |
| `astra117_password_remember` | `5` | Глубина истории паролей |
| `astra117_password_max_days` | `90` | Максимальный срок действия пароля |
| `astra117_password_min_days` | `1` | Минимальный срок до смены пароля |
| `astra117_password_warn_age` | `7` | Предупреждение об истечении, дней |
| `astra117_faillock_deny` | `5` | Неуспешных попыток до блокировки |
| `astra117_faillock_per_user` | `true` | Индивидуальные счётчики пользователей |
| `astra117_faillock_interval` | `900` | Интервал учёта неуспешных попыток, секунд |
| `astra117_faillock_unlock_time` | `900` | Время блокировки, секунд (15 минут) |
| `astra117_account_inactive_days` | `90` | Неактивность УЗ до блокировки, дней |
| `astra117_useradd_inactive_days` | `30` | INACTIVE для новых УЗ после устаревания пароля |
| `astra117_max_logins` | `2` | Максимум параллельных сеансов |
| `astra117_screensaver_delay` | `600` | Неактивность до блокировки Fly, секунд |

#### Соответствие числовых параметров ИАФ.3

Для профиля ГИС К3 значения по умолчанию сверены с формулировкой ИАФ.3. Предварительная проверка роли отклоняет значения, ослабляющие подтверждённые пороги: длину менее 12, более пяти неуспешных попыток, блокировку менее 900 секунд и срок действия пароля более 90 дней.

| Требование ИАФ.3 | Параметр проекта | Оценка |
|---|---|---|
| Минимальная длина — 12 символов | `astra117_password_minlen: 12` | Соответствует минимальному порогу |
| Алфавит не менее 70 символов; строчные и прописные буквы, цифры и специальные символы | `lcredit`, `ucredit`, `dcredit`, `ocredit` равны `-1` | Требуются символы всех четырёх классов; число 70 отдельным параметром `pam_pwquality` не задаётся и подтверждается политикой допустимого алфавита |
| Не более пяти неуспешных попыток аутентификации | `astra117_faillock_deny: 5` | Соответствует порогу; `retry=3` к аутентификации не относится |
| Блокировка на 15 минут | `astra117_faillock_unlock_time: 900` | Соответствует; 900 секунд = 15 минут |
| Смена пароля не реже одного раза в 90 дней | `astra117_password_max_days: 90` | Соответствует максимальному сроку |
| Запрет повторного использования пароля | `astra117_password_remember: 5` | Запрещены последние пять паролей; глубина истории является локальной политикой проекта |

Значения `remember=5`, `retry=3`, `PASS_MIN_DAYS=1`, `PASS_WARN_AGE=7`, `fail_interval=900`, периоды неактивности и число параллельных сеансов являются **локальной стартовой политикой проекта**. Их не следует представлять как числа, прямо предписанные приведённой формулировкой ИАФ.3. Встречающиеся в примерах документации Astra Linux значения `deny=4`, `unlock_time=3600`, `PASS_MAX_DAYS=60` и `*credit=-2` также не являются универсальными обязательными значениями: это примеры настройки, иногда более строгие, чем минимальный порог.

`fail_interval=900` — интервал учёта неуспешных попыток, а не длительность блокировки. Длительность задаёт только `unlock_time`. Параметр `retry` у `pam_pwquality` ограничивает попытки ввода нового пароля при его смене.

> [!NOTE]
> Значения по умолчанию должны быть согласованы с моделью угроз, классом защищённости ИС и организационными документами. Более строгие значения допускаются; ослабление порогов ИАФ.3 блокируется предварительной проверкой роли.

#### Совместное использование с профилем `gis_k3`

Профиль `gis_k3` может затрагивать широкий набор системных параметров, а не только парольную политику. Его содержимое зависит от установленного обновления ОС и версии пакета `astra-system-profiles`, поэтому нельзя заранее утверждать, что после импорта `minlen=12` обязательно придётся задавать вручную.

Сначала изучите профиль на целевом обновлении ОС, не импортируя его:

```bash
sudo astra-system-profiles profile list
sudo astra-system-profiles profile info gis_k3 --verbose --security-only
sudo find /usr/share/astra-system-profiles/profiles_data/gis_k3 \
  -maxdepth 2 -type f -print
sudo grep -RniE 'minlen|pwquality|pwhistory|remember|faillock|PASS_MAX_DAYS' \
  /usr/share/astra-system-profiles/profiles_data/gis_k3
```

После анализа изменений, резервного копирования и подготовки консольного доступа примените профиль на стенде штатной высокоуровневой командой и проверьте результат:

```bash
sudo astra-system-profiles profile import gis_k3
sudo astra-system-profiles profile verify gis_k3
grep -E 'pam_(pwquality|pwhistory|faillock|unix)' \
  /etc/pam.d/common-auth /etc/pam.d/common-password
grep -E 'PASS_(MAX|MIN)_DAYS|PASS_WARN_AGE' /etc/login.defs
```

Низкоуровневую команду `sudo astra-settings-import /usr/share/astra-system-profiles/profiles_data/gis_k3` следует использовать только осознанно, с учётом документации конкретного обновления. Профиль может пропускать недопустимые или отсутствующие в системе параметры, а для части настроек может потребоваться перезагрузка.

Если профиль уже установил и подтвердил нужное значение `minlen=12`, отдельная ручная настройка не требуется. Если параметр отсутствует, не применился или задан слабее, роль установит его явно. При совместном использовании сначала проверьте и примените системный профиль на стенде, затем запускайте эту роль и `verify.yml`: так итоговая парольная политика будет приведена к значениям inventory.

`astra117_account_inactive_days` и `astra117_useradd_inactive_days` не взаимозаменяемы. Первый параметр передаётся в `pam_lastlog.so inactive=` и ограничивает вход по времени последней аутентификации. Второй задаёт `INACTIVE` в `/etc/default/useradd` — число дней после истечения пароля до отключения УЗ, причём значение по умолчанию применяется к создаваемым записям. История через `pam_unix.so remember=` и блокировка через `pam_lastlog.so` предусмотрены документацией Astra Linux SE 1.8; перед реальным запуском всё равно необходимы стендовая проверка смены пароля, входа по SSH, консольного входа и `sudo`.

### Специализированные компоненты

| Переменная | По умолчанию | Назначение |
|---|---:|---|
| `astra117_virtualization_enable` | `false` | Профиль KVM/libvirt |
| `astra117_kvm_package` | `astra-kvm-secure` | Метапакет виртуализации |
| `astra117_containers_enable` | `false` | Профиль контейнеризации |
| `astra117_docker_enable` | `true` | Docker внутри контейнерного профиля |
| `astra117_podman_enable` | `false` | Podman внутри контейнерного профиля |
| `astra117_oval_manage` | `true` | Управление OVAL внутри контейнерного профиля |
| `astra117_mail_enable` | `false` | Профиль Exim4/Dovecot |
| `astra117_zabbix_agent_enable` | `false` | Установка и настройка Zabbix Agent |
| `astra117_time_service` | `systemd-timesyncd` | Служба времени: `systemd-timesyncd` или `chrony` |

## Примеры настройки

### Изменение парольной политики

Добавьте в `inventory/group_vars/all.yml`:

```yaml
astra117_password_minlen: 14
astra117_password_remember: 8
astra117_password_max_days: 60
astra117_faillock_deny: 4
astra117_faillock_unlock_time: 900
astra117_max_logins: 3
```

Перед применением проверьте diff:

```bash
ansible-playbook playbooks/site.yml --tags iaf,upd --check --diff -K
```

### Управление отдельными локальными УЗ

Список пуст по умолчанию: проект не создаёт и не удаляет пользователей без явного указания.

```yaml
astra117_local_users:
  - name: operator
    state: present
    groups: [users]
    locked: false
    faillog_max: 5

  - name: temporary
    state: present
    groups: [users]
    expires: 1830297599

  - name: obsolete-user
    state: absent
    remove: false
```

Параметр `expires` задаётся в секундах Unix. Получить значение для даты можно так:

```bash
date -d '2027-12-31 23:59:59' +%s
```

Не добавляйте реальные пароли в YAML. Управление паролями выполняйте отдельным защищённым процессом.

### Правила СКПУ для устройств

```yaml
astra117_pdac_audit_enable: true
astra117_pdac_rules:
  - 'name=dev_2,desc="flashdisk-2",allow,dev=/dev/sdb1'

astra117_pdac_rules_absent:
  - old-device-rule
```

Правила должны соответствовать синтаксису установленной версии `pdac-adm` и РКСЗ.1, п.14. Проект добавляет только заданные правила и удаляет только имена из `astra117_pdac_rules_absent`.

Проверка на узле:

```bash
sudo pdac-adm rules
```

### Пользовательские NTP-серверы

Пустой список сохраняет штатные серверы ОС ВНИИФТРИ. Для своих серверов:

```yaml
astra117_time_service: systemd-timesyncd
astra117_ntp_servers:
  - ntp1.example.local
  - ntp2.example.local
astra117_ntp_fallback_servers:
  - ntp3.example.local
```

Для `chrony`:

```yaml
astra117_time_service: chrony
astra117_ntp_servers:
  - ntp1.example.local
  - ntp2.example.local
```

### Состав событий Astra

Пакеты `syslog-ng-mod-astra`, `astra-admin-events` и `astra-event-watcher` устанавливаются, а штатные настройки предыдущих входов и уведомлений сохраняются.

Если требуется собственный состав событий:

1. подготовьте конфигурацию на эталонном узле;
2. убедитесь, что версия `syslog-ng-mod-astra` совпадает с целевыми узлами;
3. задайте содержимое в `astra117_astra_syslog_conf`;
4. проверьте работу syslog-ng на стенде.

```yaml
astra117_astra_syslog_conf: |
  # Содержимое подготовлено по РКСЗ.1 и ГОСТ Р 59548-2022.
  # Добавьте строки эталонной конфигурации здесь.
```

Дополнительные источники и назначения syslog-ng можно передать через `astra117_syslog_ng_extra_conf`.

### Инициализация AFICK

`astra117_afick_manage=true` добавляет объекты контроля, но специально **не создаёт эталонную базу автоматически**.

Рекомендуемый порядок:

1. установите обновления и необходимое ПО;
2. проверьте целостность исходного состояния;
3. завершите изменения конфигурации;
4. инициализируйте базу;
5. проверьте расписание и результат первой проверки.

```yaml
astra117_allow_disruptive: true
astra117_afick_initialize: true
```

База создаётся только если путь `astra117_afick_database` отсутствует. После этого включается таймер проверки.

Автоматическое обновление эталонной базы после каждого запуска не выполняется: это могло бы скрыть реальные нарушения целостности.

Проверка:

```bash
sudo afick -k
systemctl list-timers astra117-afick-check.timer
journalctl -u astra117-afick-check.service
```

## Виртуализация KVM/libvirt

### Минимальное включение

```yaml
astra117_virtualization_enable: true
astra117_kvm_package: astra-kvm-secure
```

Или используйте готовый пример:

```bash
ansible-playbook playbooks/site.yml \
  --limit kvm01 \
  -e @examples/virtualization.yml \
  --check --diff -K
```

Для серверного варианта при наличии соответствующего пакета в репозитории можно выбрать:

```yaml
astra117_kvm_package: astra-kvm-secure-headless
```

### Роли и пулы хранения

```yaml
astra117_libvirt_users:
  - name: vmadmin
    groups: [libvirt-admin, libvirt-adm]

astra117_libvirt_pools:
  - name: ocfs2-pool
    type: dir
    path: /mnt/ocfs2-storage
    group: libvirt-admin
    mode: '0770'
```

Проект регистрирует пулы, включает автозапуск и запускает их. Настройка OCFS2, Ceph, кластеризации и самого блочного устройства должна быть выполнена отдельно.

### Контроль целостности

По умолчанию для профиля настраиваются:

```ini
integrity_control = 1
integrity_image_control = 1
admin_group = "libvirt-admin"
keep_security_label_on_disks = 1
```

AFICK получает `/etc/libvirt` и `/usr/share/OVMF`. Для полноценной ЗПС также необходимо осознанно включить `astra117_digsig_enable` и проверить подписи файлов.

### IOMMU

```yaml
astra117_allow_disruptive: true
astra117_iommu_enable: true
astra117_iommu_vendor: intel
astra117_iommu_vms:
  - vm01
  - vm02
```

Для AMD:

```yaml
astra117_iommu_vendor: amd
```

Проект:

1. добавляет `intel_iommu=on` или `amd_iommu=on` в GRUB;
2. вызывает `update-grub`;
3. добавляет `ioapic` и `iommu` только в XML перечисленных ВМ;
4. не меняет XML остальных ВМ;
5. не перезагружает хост или ВМ автоматически.

До запуска включите виртуализацию и VT-d/AMD-Vi в UEFI/BIOS. После перезагрузки проверьте:

```bash
sudo virt-host-validate
sudo dmesg | grep -e DMAR -e IOMMU
```

### Резервное копирование libvirt

```yaml
astra117_libvirt_backup_enable: true
astra117_libvirt_backup_dir: /var/backups/libvirt
astra117_libvirt_backup_schedule: '*-*-* 02:00:00'

astra117_libvirt_backup_online: true
astra117_libvirt_backup_vms:
  - vm01
```

Ежедневно сохраняются:

- архив `/etc/libvirt`;
- XML всех ВМ через `virsh dumpxml`.

`virsh backup-begin` запускается только при `astra117_libvirt_backup_online=true` и только для ВМ из списка. Перед включением оцените место на диске, нагрузку и поддержку операции конкретными ВМ.

### Удалённый syslog для libvirt

```yaml
astra117_libvirt_remote_syslog: true
astra117_libvirt_syslog_server: 192.168.20.10
astra117_libvirt_syslog_port: 514
```

Проверьте сетевую доступность, защиту канала и параметры приёма на сервере журналов.

## Контейнеры Docker и Podman

### Минимальное включение

```yaml
astra117_containers_enable: true
astra117_docker_enable: true
astra117_podman_enable: true
```

Или:

```bash
ansible-playbook playbooks/site.yml \
  --limit container01 \
  -e @examples/containers.yml \
  --check --diff -K
```

### Rootless Docker

```yaml
astra117_container_rootless_users:
  - containeruser
```

Для перечисленных пользователей устанавливается `rootless-helper-astra` и включается соответствующий unit `rootless-docker@...`.

Проверьте на установленном обновлении ОС:

- существование пользователя;
- его мандатные атрибуты;
- сформированное имя unit;
- возможность запуска rootless-службы без `sudo`.

### Изоляция Docker

```yaml
astra117_allow_disruptive: true
astra117_docker_isolation_enable: true
```

Используется `astra-docker-isolation`; после изменения перезапускаются Docker и containerd. Проверьте совместимость рабочих контейнеров с пониженным уровнем целостности.

### OVAL и блокировка уязвимых образов

```yaml
astra117_oval_manage: true
astra117_oval_allow_run_without_db: false
astra117_oval_drop_levels: [critical, high, medium, low, none]
astra117_oval_auto_update: true
astra117_oval_update_interval: 24
```

Проект настраивает конфигурации Docker/Podman и `oval-dbd`. Строгий режим `allow_run_without_db=false` может запретить запуск контейнеров, для которых нет OVAL-описания.

Для диагностического режима можно временно разрешить запуск без OVAL:

```yaml
astra117_oval_allow_run_without_db: true
```

Это снижает строгость политики и должно быть отдельно обосновано.

Проверка:

```bash
sudo oval-db status
systemctl status oval-dbd
```

### AFICK и подписи контейнеров

В AFICK добавляются только существующие каталоги Docker/Podman. Проект не добавляет заведомо отсутствующие пути.

Подписание конкретных образов, добавление идентификаторов в `/etc/digsig/xattr_control` и обновление initramfs зависят от состава образов и выполняются оператором по РКСЗ.1. Автоматическое подписание неизвестных файлов было бы небезопасным.

### Резервное копирование контейнерной конфигурации

```yaml
astra117_container_backup_enable: true
astra117_container_backup_dir: /var/backups/containers
astra117_container_backup_paths:
  - /etc/docker
  - /etc/containers
```

Каталоги образов можно добавить в список только после оценки их размера и требований к консистентности резервной копии.

## Почтовые службы

Включение:

```yaml
astra117_mail_enable: true
astra117_mail_packages:
  - exim4
  - dovecot-imapd
  - dovecot-pop3d
```

Или:

```bash
ansible-playbook playbooks/site.yml \
  --limit mail01 \
  -e astra117_mail_enable=true \
  --check --diff -K
```

Поддерживается модульная конфигурация Exim4:

```ini
dc_use_split_config='true'
```

Настраиваются:

- удаление `X-Mailer`, `User-Agent`, `X-Originating-IP`, `Message-ID` на транспорте исходящей почты;
- запрет команд VRFY и EXPN;
- SMTP-баннер без версии;
- Dovecot `login_greeting = Dovecot ready.`;
- регламентная инвентаризация ящиков через `doveadm user '*'`.

Инвентаризация сохраняется в:

```text
/var/lib/astra117/mailboxes.txt
```

Автоматического удаления ящиков нет. Перед применением на действующем почтовом сервере проверьте существующие ACL, транспорты, TLS и маршрутизацию почты.

Проверка:

```bash
sudo exim4 -bV
sudo doveconf -n
systemctl status exim4 dovecot
```

## Мониторинг Zabbix

Проект настраивает **агент**, а не центральный сервер.

```yaml
astra117_zabbix_agent_enable: true
astra117_zabbix_server: 192.168.20.50
astra117_zabbix_server_active: 192.168.20.50
astra117_zabbix_hostname: '{{ inventory_hostname }}'
```

Запуск:

```bash
ansible-playbook playbooks/site.yml \
  --limit server01 \
  -e astra117_zabbix_agent_enable=true \
  -e astra117_zabbix_server=192.168.20.50 \
  --check --diff -K
```

После установки:

1. проверьте доступность портов Zabbix;
2. добавьте узел на сервере;
3. привяжите подходящие шаблоны;
4. настройте триггеры, оповещения и права;
5. убедитесь, что сервер получает данные.

```bash
systemctl status zabbix-agent
journalctl -u zabbix-agent
```

## Запуск по тегам

| Тег | Область |
|---|---|
| `iaf` | Идентификация и аутентификация |
| `upd` | Управление доступом |
| `rsb` | Регистрация событий и время |
| `integrity` | PARSEC, ЗПС, AFICK |
| `software_control` | Ограничение программной среды |
| `zsv` | Виртуализация |
| `zko` | Контейнеризация |
| `zep` | Электронная почта |
| `zku` | Конечные устройства |
| `zmu` | Мобильные устройства |
| `zoo` | Мониторинг состояния |
| `monitoring` | Zabbix Agent |
| `packages` | Установка пакетов |

Примеры:

```bash
# Только ИАФ и УПД
ansible-playbook playbooks/site.yml --tags iaf,upd --check --diff -K

# Только регистрация событий
ansible-playbook playbooks/site.yml --tags rsb -K

# Только виртуализация на выбранном узле
ansible-playbook playbooks/site.yml --limit kvm01 --tags zsv --check --diff -K

# Только контейнеры
ansible-playbook playbooks/site.yml --limit container01 --tags zko -K

# Только почта
ansible-playbook playbooks/site.yml --limit mail01 --tags zep -K
```

Предварительная проверка ОС и резервное копирование отмечены `always` и выполняются также при запуске по отдельным тегам.

## Проверка результата

### Автоматическая проверка

```bash
ansible-playbook playbooks/verify.yml -K
```

Для одного узла:

```bash
ansible-playbook playbooks/verify.yml --limit workstation01 -K
```

Playbook проверяет:

- состояние `auditd`, `syslog-ng` и выбранной службы времени;
- наличие параметров PAM;
- ограничение `maxlogins`;
- постоянные правила аудита;
- активность запрошенных механизмов PARSEC;
- конфигурацию Exim4, если включён почтовый профиль;
- доступность libvirt, если включена виртуализация;
- состояние OVAL, если включены контейнеры.

### Ручная проверка базовых служб

```bash
systemctl is-active auditd syslog-ng
systemctl is-enabled auditd syslog-ng
sudo auditctl -l
timedatectl status
```

### Проверка PAM и сеансов

```bash
grep -E 'pam_(pwquality|faillock|lastlog|unix)' \
  /etc/pam.d/common-auth /etc/pam.d/common-password

grep -E 'PASS_(MAX|MIN|WARN)_DAYS|PASS_WARN_AGE' /etc/login.defs
grep INACTIVE /etc/default/useradd
cat /etc/security/limits.d/90-astra117.conf
```

Состояние блокировки конкретного пользователя:

```bash
sudo faillock --user operator
sudo faillog -u operator
```

### Проверка PARSEC и AFICK

```bash
sudo astra-mic-control is-enabled
sudo astra-mac-control is-enabled
sudo astra-digsig-control is-enabled
sudo afick -k
```

Выполняйте только те команды, которые относятся к включённым механизмам и поддерживаются установленным обновлением ОС.

### Проверка systemd-таймеров

```bash
systemctl list-timers 'astra117-*'
```

Основные задания:

| Unit | Назначение |
|---|---|
| `astra117-afick-check.timer` | Регламентный контроль целостности |
| `astra117-libvirt-backup.timer` | Резервное копирование libvirt |
| `astra117-container-backup.timer` | Резервное копирование контейнерной конфигурации |
| `astra117-mailbox-inventory.timer` | Инвентаризация почтовых ящиков |
| `astra117-wireless-disable.service` | Сохранение блокировки радиоинтерфейсов |

Диагностика конкретного задания:

```bash
journalctl -u astra117-afick-check.service
journalctl -u astra117-libvirt-backup.service
journalctl -u astra117-container-backup.service
```

## Резервные копии и откат

### Что сохраняется

Перед реальным применением роль копирует существующие конфигурации в:

```text
/var/backups/astra117/<метка_времени>/
```

Дополнительно отдельные задачи используют параметр Ansible `backup: true`.

Специализированные каталоги:

```text
/var/backups/libvirt/
/var/backups/containers/
```

Резервное копирование конфигураций **не заменяет** полный образ системы, снимок ВМ и резервное копирование прикладных данных.

### Общий порядок отката

1. Остановите дальнейшие запуски Ansible на узле.
2. Сохраните текущие файлы перед восстановлением.
3. Определите каталог нужного запуска.
4. Восстановите только необходимые файлы.
5. Перезапустите связанные службы.
6. Для GRUB выполните `update-grub`.
7. Проверьте систему и при необходимости перезагрузите её.

Пример восстановления PAM-файла. Путь к резервной копии замените на фактический:

```bash
sudo cp -a /etc/pam.d/common-auth /root/common-auth.before-restore
sudo cp -a \
  /var/backups/astra117/20261216T120000/common-auth \
  /etc/pam.d/common-auth
```

> [!CAUTION]
> Восстановление PAM выполняйте с открытой административной сессией и доступной локальной консолью. Не закрывайте текущий root-сеанс до проверки нового входа.

Откат установленных пакетов, мандатных меток, подписей и параметров ядра не сводится к копированию одного файла. Выполняйте его по эксплуатационной документации Astra Linux.

### Отключение заданий проекта

При необходимости остановите конкретный таймер:

```bash
sudo systemctl disable --now astra117-afick-check.timer
sudo systemctl disable --now astra117-libvirt-backup.timer
sudo systemctl disable --now astra117-container-backup.timer
sudo systemctl disable --now astra117-mailbox-inventory.timer
```

Выполняйте только команды для существующих на узле unit.

## Диагностика и типовые ошибки

### `preflight` сообщает о неподдерживаемой ОС

Проверьте:

```bash
cat /etc/os-release
ansible TARGET -m setup -a 'filter=ansible_distribution*'
```

Роль рассчитана на Astra Linux SE 1.8 и проверяет `VERSION_ID`. Не отключайте проверку для других ОС: пути, пакеты и механизмы могут отличаться.

### Не удаётся установить пакет

Проверьте репозитории и доступность пакета:

```bash
sudo apt update
apt-cache policy astra-safepolicy syslog-ng-mod-astra
apt-cache search PACKAGE_NAME
```

Если пакеты уже установлены и репозиторий временно недоступен, можно запустить роль с:

```yaml
astra117_manage_packages: false
```

Это не устраняет отсутствующие зависимости: соответствующие команды и службы должны уже существовать на узле.

### Ошибка SSH или sudo

```bash
ssh admin@192.168.10.21
ansible workstation01 -m ping -vvv -k -K
```

Проверьте:

- адрес и SSH-порт;
- ключи и права на них;
- SSH-пользователя;
- членство в группе администраторов;
- правила `sudo`;
- необходимость опций `-k` и `-K`.

### Пользователь заблокирован после ошибок аутентификации

На консоли или через другую административную сессию:

```bash
sudo faillock --user operator
sudo faillock --user operator --reset
```

Если УЗ заблокирована явно:

```bash
sudo usermod -U operator
```

После восстановления доступа проверьте параметры `deny`, `fail_interval`, `unlock_time` и индивидуальные настройки `faillog`.

### Служба Fly не настраивается

На сервере без графической подсистемы файл темы может отсутствовать. В этом случае задача настройки Fly пропускается — это ожидаемое поведение.

Проверка:

```bash
ls -l /usr/share/fly-wm/theme.master/themerc
```

### Таймер AFICK не включается

Проверьте наличие базы:

```bash
sudo ls -l /var/lib/afick/
```

Таймер включается после появления базы или при явно разрешённой инициализации. Не создавайте эталонную базу на непроверенной системе.

Диагностика:

```bash
sudo afick -k
journalctl -u astra117-afick-check.service
```

### Контейнер не запускается из-за OVAL

Проверьте:

```bash
sudo oval-db status
journalctl -u oval-dbd
journalctl -u docker
```

Причины могут быть в отсутствии OVAL-описания, найденных уязвимостях или выбранном уровне `drop`. Не отключайте проверку до анализа конкретного образа.

### Ошибка `augenrules --load`

Сначала проверьте состав объединённого файла, действующие правила и существование путей `-w`:

```bash
ls -l /etc/audit/rules.d/
sudo nl -ba /etc/audit/audit.rules | sed -n '1,120p'
sudo augenrules --check
sudo auditctl -l
journalctl -u auditd
```

Для Astra Linux SE с `syslog-ng-mod-astra` проверьте пару ссылок:

```bash
ls -l /etc/audit/rules.d/astra-syslog*.rules
```

Если существует профильная `astra-syslog-se.rules`, роль удаляет только базовую символическую ссылку `astra-syslog.rules`, ведущую на ожидаемый файл пакета. Целевые файлы в `/usr/share/syslog-ng-mod-astra/` не изменяются. Неизвестный обычный файл или другая ссылка автоматически не удаляются: роль останавливается для ручного анализа.

Ошибка `Rule exists` означает конфликт с уже загруженным эквивалентным правилом. Роль учитывает содержимое символических ссылок и не повторяет штатные правила в `90-astra117.rules`. Проверка `verify.yml` анализирует итоговый `auditctl -l`, поскольку нужное правило может принадлежать файлу ОС, а не файлу роли.

`augenrules` выносит последнюю директиву `-D` в начало итогового файла, последние `-b` и `-f` — вслед за ней, а `-e` — в конец. Поэтому локальный `90-astra117.rules` содержит только дополнительные `-w`/`-a` и опциональный `-e 2`; глобальные параметры остаются под управлением штатных файлов ОС.

Если установлено `astra117_audit_immutable=true`, изменение правил потребует перезагрузки после корректировки файла. Успешный запуск playbook без срабатывания обработчика `reload audit rules` не заменяет ручную проверку `sudo augenrules --load` и `sudo auditctl -l` после устранения ошибки.

### Не работает IOMMU

Проверьте:

- поддержку Intel VT-d или AMD-Vi процессором и платформой;
- настройки UEFI/BIOS;
- правильность `astra117_iommu_vendor`;
- параметры GRUB;
- выполненную перезагрузку;
- XML конкретной ВМ.

```bash
grep CMDLINE /etc/default/grub
sudo virt-host-validate
sudo dmesg | grep -e DMAR -e IOMMU
sudo virsh -c qemu:///system dumpxml vm01
```

### После изменения Exim4 не перезапускается служба

```bash
sudo exim4 -bV
sudo update-exim4.conf
journalctl -u exim4
```

Проверьте конфликты с существующими ACL, транспортами и настройками баннера.

### Общий сбор диагностической информации

```bash
systemctl --failed
journalctl -b -p err
sudo auditctl -s
timedatectl status
df -h
```

Не публикуйте в GitHub Issues журналы с реальными IP-адресами, именами пользователей, токенами, доменными данными и содержимым защищаемых файлов.

## Ограничения

1. **Только Astra Linux SE 1.8.** Применение к другим ОС или обновлениям требует отдельной адаптации.
2. **Локальная политика превалирует.** Правила СКПУ, профили Киоск-2, мандатные атрибуты и состав событий не могут быть универсальными.
3. **ЕПП не перенастраивается.** FreeIPA/ALD Pro, Kerberos, LDAP и токены сохраняются; доменные политики задаются средствами домена.
4. **Нет автоматической перезагрузки.** Изменения МКЦ/МРД/ЗПС, GRUB и IOMMU требуют контролируемой перезагрузки оператором.
5. **Нет автоматического обновления эталона AFICK.** Обновление базы должно быть осознанным административным действием.
6. **Нет автоматической подписи неизвестных файлов.** Подписание образов и файлов выполняется по локальной политике.
7. **ЗМУ зависит от режима устройства.** Соответствующие меры относятся к x86-64 в режиме «Мобильный», как указано в официальной таблице.
8. **Автоматические тесты СЗИ зависят от обновления.** Инструмент `astra-security-tests` доступен не в каждой сборке; в документации Astra указано начиная с 1.8.7.
9. **Zabbix разворачивается только как агент.** Центральный сервер и его шаблоны настраиваются отдельно.
10. **Проверка на реальном прикладном стеке обязательна.** Статический анализ не выявляет все несовместимости с конкретным ПО.

## Проверка качества проекта

В проекте выполнены:

- `ansible-playbook --syntax-check` для `site.yml` и `verify.yml`;
- `yamllint`;
- `ansible-lint` на профиле production;
- проверка рендеринга шаблонов;
- проверка синтаксиса shell-сценариев;
- проверка Python-сценария настройки IOMMU;
- тест идемпотентности XML: повторный запуск возвращает `UNCHANGED`;
- контроль матрицы: 96 мер, из них 48 поддерживаемых.

Для повторения статических проверок на управляющем узле:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install 'ansible-core>=2.15' yamllint ansible-lint

ansible-playbook playbooks/site.yml --syntax-check
ansible-playbook playbooks/verify.yml --syntax-check
yamllint -c .yamllint .
ansible-lint -p playbooks/site.yml playbooks/verify.yml
```

Статические проверки не заменяют интеграционный тест на Astra Linux SE 1.8.

### Рекомендуемый сценарий тестирования изменений

1. Создайте чистую ВМ с Astra Linux SE 1.8.
2. Настройте официальный репозиторий и снимок ВМ.
3. Запустите базовый профиль с `--check --diff`.
4. Выполните реальный запуск.
5. Повторите запуск и проверьте отсутствие неожиданных изменений.
6. Запустите `verify.yml`.
7. Проверьте SSH, sudo, PAM и прикладное ПО.
8. Протестируйте специализированный профиль отдельно.
9. Проверьте перезагрузку и восстановление из снимка.
10. Только после этого переносите изменения в основную ветку.

## Рекомендации для разработчиков

При доработке проекта:

- сохраняйте идемпотентность задач;
- используйте `ansible.builtin`, если нет обоснованной необходимости во внешней коллекции;
- не добавляйте опасные настройки со значением `true` по умолчанию;
- для блокирующих настроек добавляйте проверку `astra117_allow_disruptive`;
- для команд явно задавайте `changed_when` и при необходимости `failed_when`;
- не используйте `shell`, если достаточно `command` или специализированного модуля;
- задавайте владельца и режим управляемых файлов;
- не удаляйте существующие учётные записи, правила и каталоги без явного списка;
- не выводите пароли, токены и чувствительные значения в лог;
- обновляйте [матрицу покрытия](docs/coverage.csv) при изменении функциональности;
- добавляйте проверку в `verify.yml` для новой настройки;
- запускайте `yamllint` и `ansible-lint` перед pull request.

Предлагаемый формат pull request:

```text
1. Какая мера или задача изменена.
2. Ссылка на официальную документацию.
3. На каком обновлении Astra Linux 1.8 проверено.
4. Команда проверки и результат.
5. Результат повторного запуска.
6. Влияние на существующие системы.
7. Способ отката.
```

Не включайте в pull request реальные inventory, адреса заказчика, журналы безопасности и секреты.

## FAQ

### Нужно ли устанавливать Ansible на каждую машину Astra Linux?

Нет. Ansible устанавливается на управляющем узле. На целевых узлах требуются SSH, Python и sudo.

### Можно ли запустить проект локально на самой машине Astra Linux?

Да, если настроить локальное подключение в inventory и выполнить требования Ansible. Однако для нескольких узлов удобнее использовать отдельный управляющий хост.

### Удаляет ли проект существующих пользователей?

Нет. Удаление выполняется только для УЗ, явно перечисленных со `state: absent` в `astra117_local_users`.

### Меняет ли проект доменные парольные политики FreeIPA/ALD Pro?

Нет. Локальные PAM-настройки не заменяют централизованную политику домена. Доменные параметры настраиваются отдельно.

### Создаётся ли эталонная база AFICK автоматически?

Нет. Для инициализации необходимо явно задать `astra117_afick_initialize=true` и `astra117_allow_disruptive=true` после проверки исходного состояния.

### Включается ли ЗПС по умолчанию?

Нет. ЗПС, МКЦ, МРД и другие потенциально блокирующие механизмы по умолчанию выключены.

### Перезагружает ли проект сервер?

Нет. Перезагрузка выполняется оператором после анализа изменений и проверки аварийного доступа.

### Можно ли использовать только часть мер?

Да. Используйте теги, `--limit` и отдельные переменные профилей. Например:

```bash
ansible-playbook playbooks/site.yml --limit server01 --tags rsb -K
```

### Можно ли временно отключить установку пакетов?

Да:

```yaml
astra117_manage_packages: false
```

Все необходимые компоненты должны быть установлены заранее.

### Есть ли автоматический откат одной командой?

Нет. Резервные копии создаются, но откат выполняется осознанно для конкретной подсистемы. Для полного восстановления используйте снимок ВМ или резервный образ системы.

### Доказывает ли успешный запуск соответствие приказу №117?

Нет. Успешный запуск подтверждает применение выбранных настроек, но не заменяет анализ требований, модель угроз, организационные меры и оценку соответствия всей ИС.

### Где посмотреть неподдерживаемые меры?

В файле [`docs/coverage.csv`](docs/coverage.csv) указаны все 96 мер, уровни поддержки и причина исключения мер, требующих внешних средств.

## Источники

1. [Официальная таблица возможностей выполнения требований приказа ФСТЭК России №117 средствами Astra Linux SE 1.8](https://wiki.astralinux.ru/pages/viewpage.action?pageId=471538657).
2. [Официальные рекомендации по настройке безопасности Astra Linux SE X.8](https://wiki.astralinux.ru/pages/viewpage.action?pageId=53643494).
3. [Профили системы Astra Linux](https://wiki.astralinux.ru/flydoc/latest/profili-sistemy-509384076.html).
4. [Руководство по комплексу средств защиты, часть 1, пункт 18.3](https://wiki.astralinux.ru/pages/viewpage.action?pageId=542835440).
5. Эксплуатационная документация Astra Linux SE 1.8: ОП, РА.1 и РКСЗ.1 — ссылки на соответствующие разделы приведены в официальной таблице.
6. [Документация Ansible](https://docs.ansible.com/).
7. [Матрица покрытия проекта](docs/coverage.csv).

Если официальная таблица или эксплуатационная документация обновились, сверьте задачи и параметры роли перед применением новой версии проекта.
