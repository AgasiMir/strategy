from pydantic import ValidationError

from logger import get_logger
from user_schema import User

log = get_logger(__name__)
keys = ["name", "contact_type", "contact", "content"]

def validate_user(user: dict[str, str]) -> User | None:
    try:
        return User(**user)
    except ValidationError as exc:
        log.warning("Invalid user %r: %s", user, exc.errors())
        return None


def user_to_dict(user: str) -> dict[str, str] | None:
    try:
        dict_user = dict(zip(keys, user.split(", "), strict=True))
        return dict_user
    except ValueError:
        log.warning("Invalid user %r", user)
        return None
