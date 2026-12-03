from src.senders import EmailSender, Sender, TelegramSender
from src.user_schema import ContactType, User


class Notifications:
    def __init__(self, sender: Sender):
        self.sender = sender

    def notify(self, user: User) -> str:
        return self.sender.send(user)


notification_strategies_map: dict[ContactType, type[Sender]] = {
    ContactType.EMAIL: EmailSender,
    ContactType.TELEGRAM: TelegramSender,
}
