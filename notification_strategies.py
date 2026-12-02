from senders import EmailSender, Sender, TelegramSender
from user_schema import ContactType, User


class Notifications:
    def __init__(self, sender: Sender):
        self.sender = sender

    def notify(self, user: User):
        return self.sender.send(user)


notification_strategies: dict[ContactType, type[Sender]] = {
    "email": EmailSender,
    "telegram": TelegramSender,
}
