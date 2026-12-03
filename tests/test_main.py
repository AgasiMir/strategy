import logging

from pytest import mark, param

from src.main import send_notifications


def _info_messages(caplog) -> list[str]:
    """Только INFO-сообщения (WARNING от валидации сюда не попадают)."""
    return [record.getMessage() for record in caplog.records if record.levelno == logging.INFO]


@mark.parametrize(
    "users, expected_messages",
    [
        param(
            ["Jhon, telegram, 12345678, some_content"],
            ["TELEGRAM: 12345678. Hello, Jhon! some_content"],
            id="single_valid_telegram_user",
        ),
        param(
            [
                "Jhon, email, name@example.com, some_content",
                "Jack, telegram, 12345, some_content",
            ],
            [
                "EMAIL: name@example.com. Hello, Jhon! some_content",
                "TELEGRAM: 12345. Hello, Jack! some_content",
            ],
            id="two_valid_users_keep_order",
        ),
        # невалидный email -> validate_user вернёт None -> INFO не пишется
        param(
            ["Jhon, email, name@example, some_content"],
            [],
            id="invalid_email_produces_no_info",
        ),
        # неверное число полей -> user_to_dict вернёт None -> INFO не пишется
        param(
            ["Jhon, email"],
            [],
            id="malformed_user_produces_no_info",
        ),
        param([], [], id="empty_list"),
    ],
)
def test_send_notifications_logs_valid_users(caplog, users, expected_messages):
    with caplog.at_level(logging.INFO):
        result = send_notifications(users)

    # функция по контракту ничего не возвращает
    assert result is None
    # а наблюдаемый эффект — INFO-сообщения по каждому валидному пользователю
    assert _info_messages(caplog) == expected_messages


def test_send_notifications_warns_on_invalid_user(caplog):
    with caplog.at_level(logging.INFO):
        send_notifications(["Jhon, email, name@example, some_content"])

    assert _info_messages(caplog) == []

    warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "Invalid user" in warnings[0].getMessage()
