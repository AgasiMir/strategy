from pytest import mark, param, raises

from src.notification_strategies import Notifications, notification_strategies_map
from src.senders import EmailSender, Sender, TelegramSender
from src.user_schema import ContactType, User


@mark.parametrize(
    "sender_type, expected_class",
    [
        param("email", EmailSender, id="email_sender"),
        param("telegram", TelegramSender, id="telegram_sender"),
    ],
)
def test_notification_strategies(sender_type, expected_class):
    assert notification_strategies_map[sender_type] == expected_class
    assert issubclass(notification_strategies_map[sender_type], Sender)


def test_registry_covers_all_contact_types():
    """В реестре должны быть ровно все значения ContactType (без пропусков и лишних)."""
    assert set(notification_strategies_map) == {contact.value for contact in ContactType}


def test_registry_lookup_by_enum_key():
    """Поиск по enum-ключу работает благодаря StrEnum."""
    assert notification_strategies_map[ContactType.EMAIL] is EmailSender
    assert notification_strategies_map[ContactType.TELEGRAM] is TelegramSender


@mark.parametrize("unknown_type", ["unknown", "telegrammm", ""])
def test_registry_unknown_key_raises_key_error(unknown_type):
    with raises(KeyError):
        notification_strategies_map[unknown_type]


@mark.parametrize("sender_class", [EmailSender, TelegramSender])
def test_registered_senders_are_instantiable(sender_class):
    assert isinstance(sender_class(), Sender)


def test_sender_is_abstract():
    """Абстрактный базовый класс нельзя инстанциировать напрямую."""
    with raises(TypeError):
        Sender()


@mark.parametrize(
    "sender_class, user_data, expected",
    [
        param(
            EmailSender,
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            "EMAIL: name@example.com. Hello, Jhon! some_content",
            id="email_exact_message",
        ),
        param(
            TelegramSender,
            {
                "name": "Jack",
                "contact_type": "telegram",
                "contact": "12345",
                "content": "some_content",
            },
            "TELEGRAM: 12345. Hello, Jack! some_content",
            id="telegram_exact_message",
        ),
        param(
            EmailSender,
            {
                "name": "Иван",
                "contact_type": "email",
                "contact": "ivan@example.com",
                "content": "привет",
            },
            "EMAIL: ivan@example.com. Hello, Иван! привет",
            id="email_unicode_preserved",
        ),
        param(
            TelegramSender,
            {
                "name": "Group",
                "contact_type": "telegram",
                "contact": "-1001234567890",
                "content": "hi",
            },
            "TELEGRAM: -1001234567890. Hello, Group! hi",
            id="telegram_negative_id",
        ),
    ],
)
def test_sender_exact_output(sender_class, user_data, expected):
    user = User(**user_data)
    message = sender_class().send(user)
    assert message == expected
    assert isinstance(message, str)


@mark.parametrize(
    "sender_type, expected_class, user_data",
    [
        param(
            "email",
            EmailSender,
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            id="email_sender",
        ),
        param(
            "telegram",
            TelegramSender,
            {
                "name": "Jack",
                "contact_type": "telegram",
                "contact": "12345",
                "content": "some_content",
            },
            id="telegram_sender",
        ),
    ],
)
def test_notification_class(sender_type, expected_class, user_data):
    sender = notification_strategies_map[sender_type]()
    notification = Notifications(sender)
    user = User(**user_data)

    assert isinstance(notification, Notifications)
    assert isinstance(notification.sender, expected_class)
    assert notification.notify(user) == sender.send(user)


class RecordingSender(Sender):
    """Фейковый сендер для проверки делегирования в отрыве от реальных стратегий."""

    def __init__(self):
        self.received: User | None = None

    def send(self, user: User) -> str:
        self.received = user
        return "sent"


def test_notifications_delegates_to_sender():
    fake = RecordingSender()
    notification = Notifications(fake)
    user = User(
        name="Jhon",
        contact_type="email",
        contact="name@example.com",
        content="some_content",
    )

    result = notification.notify(user)

    assert result == "sent"
    assert notification.sender is fake
    assert fake.received is user
