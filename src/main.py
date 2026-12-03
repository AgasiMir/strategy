from src.logger import configure_logging, get_logger
from src.notification_strategies import Notifications, notification_strategies_map
from src.user_schema import User
from src.user_validation import user_to_dict, validate_user

log = get_logger(__name__)


users: list[str] = [
    "Jhon, email, name@example.com, some_content",
    "Jack, telegram, 12345678, some_content",
    "Jill, telegram, 98765432, some_content",
    "Max, email, name@example.com, some_content",
    "Max, email, name@example, some_content",
]


def send_notifications(users: list[str]) -> None:
    for user in users:
        dict_user: dict[str, str] | None = user_to_dict(user)
        if dict_user is None:
            continue
        valid_user: User | None = validate_user(dict_user)

        if valid_user is not None:
            sender = notification_strategies_map[valid_user.contact_type]()
            notification = Notifications(sender)
            log.info(notification.notify(valid_user))


if __name__ == "__main__":
    configure_logging()
    send_notifications(users)
