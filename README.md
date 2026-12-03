# ASH Task 3 — отправка уведомлений пользователям

Учебный проект на Python 3.12, демонстрирующий связку **Pydantic-валидации** и
паттерна **«Стратегия»** для отправки уведомлений пользователям через разные
каналы (email и Telegram).

## Возможности

- Парсинг пользователей из строки формата `name, contact_type, contact, content`.
- Строгая валидация данных через Pydantic (дискриминированное объединение контактов).
- Поддержка двух каналов: `email` и `telegram`.
- Выбор отправителя по типу контакта через реестр стратегий.
- Логирование результата отправки и причин отбраковки невалидных записей.
- Полное покрытие тестами, проверка типов `mypy` и линтинг `ruff`.

## Требования

- Python **3.12+**
- [uv](https://docs.astral.sh/uv/) — менеджер зависимостей и виртуальных окружений

## Установка

```bash
uv sync
```

Команда создаст виртуальное окружение и установит зависимости проекта и
dev-группы (`pytest`, `pytest-cov`, `mypy`, `ruff`).

## Запуск

```bash
uv run python -m src.main
```

Скрипт обрабатывает список пользователей, заданный в [`src/main.py`](src/main.py:9),
и пишет в лог по строке на каждого валидного пользователя. Пример вывода:

```
05:12:01 [INFO] src.main: EMAIL: name@example.com. Hello, Jhon! some_content
05:12:01 [INFO] src.main: TELEGRAM: 12345678. Hello, Jack! some_content
05:12:01 [WARNING] src.user_validation: Invalid user ...: [{'type': 'value_error', ...}]
```

## Формат входных данных

Каждый пользователь — строка с четырьмя полями, разделёнными строго `", "`
(запятая и пробел):

```
<name>, <contact_type>, <contact>, <content>
```

| Поле           | Описание                                             | Ограничения                         |
| -------------- | ---------------------------------------------------- | ----------------------------------- |
| `name`         | Имя пользователя                                     | непустая строка                     |
| `contact_type` | Канал связи                                          | `email` или `telegram`              |
| `contact`      | Email-адрес для `email`, числовой id для `telegram`  | валидный email / целое число        |
| `content`      | Текст уведомления                                    | непустая строка                     |

Примеры корректных записей:

```
Jhon, email, name@example.com, some_content
Jack, telegram, 12345678, some_content
Group, telegram, -1001234567890, some_content
```

Правила разбора:

- неверное число полей (меньше или больше четырёх) → запись отбрасывается;
- неверный разделитель (например, `", "` без пробела) → запись отбрасывается;
- запятая внутри `content` считается разделителем и приводит к отбраковке;
- структурный разбор **не** проверяет семантику — это делает Pydantic на
  следующем шаге (например, пустой `content` распарсится, но не пройдёт валидацию).

## Архитектура

```
src/
├── user_schema.py          # Pydantic-модели User и контактов
├── user_validation.py      # разбор строки и валидация
├── senders.py              # абстракция Sender + EmailSender/TelegramSender
├── notification_strategies.py  # Notifications и реестр стратегий
├── logger.py               # настройка логирования
└── main.py                 # точка входа
```

### Схема данных

- [`ContactType`](src/user_schema.py:7) — `StrEnum` со значениями `email` и `telegram`.
- [`EmailContact`](src/user_schema.py:12) и [`TelegramContact`](src/user_schema.py:17) —
  модели контактов с полями `contact_type` и `contact`.
- [`Contact`](src/user_schema.py:22) — дискриминированное объединение по `contact_type`.
- [`User`](src/user_schema.py:25) — модель пользователя с полями `name`, `content`
  и `channel` (`Contact`).

Модель `User` умеет принимать «плоский» словарь (`contact_type` + `contact`):
это делает `model_validator` в режиме `before`, который упаковывает данные в
поле `channel`. Для удобства наружу проброшены свойства `contact_type` и `contact`.

### Паттерн «Стратегия»

[`Sender`](src/senders.py:6) — абстрактный базовый класс с методом `send()`.
Конкретные реализации [`EmailSender`](src/senders.py:12) и
[`TelegramSender`](src/senders.py:17) формируют текст сообщения.
[`Notifications`](src/notification_strategies.py:5) делегирует отправку выбранной
стратегии, а [`notification_strategies_map`](src/notification_strategies.py:13)
сопоставляет `ContactType` с классом отправителя.

## Разработка

```bash
# тесты с отчётом покрытия (HTML в htmlcov/)
uv run pytest

# проверка типов
uv run mypy src tests

# линтинг и форматирование
uv run ruff check .
uv run ruff format .
```

Конфигурация:

- [`pytest.ini`](pytest.ini:1) — `pythonpath` и покрытие `src`;
- [`ruff.toml`](ruff.toml:1) — длина строки 100, набор правил `E, F, I, UP, B, SIM`;
- [`pyproject.toml`](pyproject.toml:1) — зависимости и метаданные проекта.

## Тесты

```
tests/
├── test_schemas.py          # валидация Pydantic-моделей
├── test_user_validation.py  # разбор строк и validate_user
├── test_strategies.py       # отправители и делегирование
└── test_main.py             # сквозной сценарий send_notifications
```
