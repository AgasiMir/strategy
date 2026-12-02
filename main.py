from abc import ABC, abstractmethod
from time import sleep

from pydantic import BaseModel, EmailStr, ValidationError

users: list[str] = [
    "Jhon, email, name@example.com, some_content",
    "Jack, telegram, 12345678, some_content",
    "Jill, telegram, 98765432, some_content",
    "Max, email, name@example.com, some_content",
    "WrongUser, email, nameexample.com, some_content",
    "WrongUser_2, telegram, 987654ds32, some_content",
]


class User(BaseModel):
    name: str
    contact_type: str
    contact: EmailStr | int
    content: str


class Sender(ABC):
    @abstractmethod
    def send(self, user: User) -> None:
        raise NotImplementedError


class EmailSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"


class TelegramSender(Sender):
    def send(self, user: User) -> str:
        return f"{user.contact_type.upper()}: {user.contact}. Hello, {user.name}! {user.content}"


class Notifications:
    def __init__(self, sender: Sender):
        self.sender = sender

    def notify(self, user: User):
        return self.sender.send(user)


notification_strategies: dict[str, type[Sender]] = {
    "email": EmailSender,
    "telegram": TelegramSender,
}


def validate_user(user: dict) -> User | None:
    try:
        return User(**user)
    except ValidationError:
        return None


def user_to_dict(user: str) -> dict:
    keys = ["name", "contact_type", "contact", "content"]
    try:
        dict_user = dict(zip(keys, user.split(", "), strict=True))
        return dict_user
    except ValueError as err:
        raise ValueError("Некорректное количество полей") from err


def send_notifications(users: dict[str]):
    for user in users:
        dict_user: dict[str] = user_to_dict(user)
        valid_user: User = validate_user(dict_user)

        if valid_user:
            print("-" * 75)
            print(notification_strategies[valid_user.contact_type]().send(valid_user))

            #print(Notifications(notification_strategies[valid_user.contact_type]()).notify(valid_user))


if __name__ == "__main__":
    send_notifications(users)
