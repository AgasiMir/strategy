from abc import ABC, abstractmethod

from user_schema import User


class Sender(ABC):
    @abstractmethod
    def send(self, user: User) -> str:
        raise NotImplementedError


class EmailSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"


class TelegramSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"
