from collections.abc import Mapping

from pydantic import ValidationError

from src.logger import get_logger
from src.user_schema import User

log = get_logger(__name__)
keys = ["name", "contact_type", "contact", "content"]


def validate_user(user: Mapping[str, object]) -> User | None:
    try:
        return User.model_validate(user)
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
