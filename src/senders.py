from abc import ABC, abstractmethod

from src.user_schema import User


class Sender(ABC):
    @abstractmethod
    def send(self, user: User) -> str:
        pass


class EmailSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"


class TelegramSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"
