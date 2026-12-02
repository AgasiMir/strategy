from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, EmailStr, Field, model_validator


class ContactType(StrEnum):
    EMAIL = "email"
    TELEGRAM = "telegram"


class EmailContact(BaseModel):
    contact_type: Literal[ContactType.EMAIL]
    contact: EmailStr


class TelegramContact(BaseModel):
    contact_type: Literal[ContactType.TELEGRAM]
    contact: int


Contact = Annotated[EmailContact | TelegramContact, Field(discriminator="contact_type")]


class User(BaseModel):
    name: str = Field(min_length=1)
    content: str = Field(min_length=1)
    channel: Contact

    @model_validator(mode="before")
    @classmethod
    def _pack_flat_channel(cls, data: Any) -> Any:
        """Принимает плоский dict (contact_type + contact) и упаковывает его в channel."""
        if not isinstance(data, dict) or "channel" in data:
            return data
        return {
            "name": data.get("name"),
            "content": data.get("content"),
            "channel": {
                "contact_type": data.get("contact_type"),
                "contact": data.get("contact"),
            },
        }

    @property
    def contact_type(self) -> ContactType:
        return self.channel.contact_type

    @property
    def contact(self) -> EmailStr | int:
        return self.channel.contact
