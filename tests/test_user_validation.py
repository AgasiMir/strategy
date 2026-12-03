from types import NoneType

from pytest import mark, param

from src.user_schema import ContactType, User
from src.user_validation import user_to_dict, validate_user


@mark.parametrize(
    "user, expected",
    [
        param(
            "Jhon, email, name@example.com, some_content",
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            id="valid_user",
        ),
        # ---------- invalid: wrong number of fields (strict zip) ----------
        param("Jhon", None, id="too_few_fields_one"),
        param("Jhon, email", None, id="too_few_fields_two"),
        param("Jhon, email, name@example.com", None, id="too_few_fields_three"),
        param(
            "Jhon, email, name@example.com, some_content, extra",
            None,
            id="too_many_fields",
        ),
        param("", None, id="empty_string"),
        # ---------- invalid: wrong separator ----------
        param(
            "Jhon,email,name@example.com,some_content",
            None,
            id="no_space_after_comma",
        ),
        # ---------- content contains the separator -> split into extra field ----------
        param(
            "Jhon, email, name@example.com, hello, world",
            None,
            id="content_with_separator",
        ),
        # ---------- structural parsing does NOT validate semantics ----------
        param(
            "Jhon, email, name@example.com, ",
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "",
            },
            id="empty_content_parsed_as_dict",
        ),
        # ---------- double space after comma is kept inside the value ----------
        param(
            "Jhon,  email, name@example.com, some_content",
            {
                "name": "Jhon",
                "contact_type": " email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            id="double_space_after_comma_kept_in_value",
        ),
    ],
)
def test_user_to_dict(user: str, expected: dict[str, str] | None):
    result = user_to_dict(user)
    assert result == expected
    if expected is None:
        assert type(result) is NoneType
    else:
        assert type(result) is dict


@mark.parametrize(
    "user, expected",
    [
        # ---------- valid ----------
        param(
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            User,
            id="valid_email_user",
        ),
        param(
            {
                "name": "Jack",
                "contact_type": "telegram",
                "contact": "12345",
                "content": "some_content",
            },
            User,
            id="valid_telegram_user",
        ),
        param(
            {
                "name": "Jack",
                "contact_type": ContactType.TELEGRAM,
                "contact": 12345,
                "content": "some_content",
            },
            User,
            id="valid_telegram_enum_and_int_contact",
        ),
        param(
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
                "extra": "ignored",
            },
            User,
            id="valid_with_extra_key_ignored",
        ),
        # ---------- invalid: contact ----------
        param(
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example",
                "content": "some_content",
            },
            NoneType,
            id="invalid_email_contact",
        ),
        param(
            {
                "name": "Jhon",
                "contact_type": "telegram",
                "contact": "abc",
                "content": "some_content",
            },
            NoneType,
            id="invalid_telegram_contact",
        ),
        # ---------- invalid: contact_type ----------
        param(
            {
                "name": "Jhon",
                "contact_type": "unknown",
                "contact": "name@example.com",
                "content": "some_content",
            },
            NoneType,
            id="invalid_unknown_contact_type",
        ),
        # ---------- invalid: required fields / min_length ----------
        param(
            {
                "name": "",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "some_content",
            },
            NoneType,
            id="invalid_empty_name",
        ),
        param(
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
                "content": "",
            },
            NoneType,
            id="invalid_empty_content",
        ),
        # ---------- invalid: missing keys ----------
        param(
            {
                "name": "Jhon",
                "contact_type": "email",
                "contact": "name@example.com",
            },
            NoneType,
            id="invalid_missing_content",
        ),
        param(
            {
                "name": "Jhon",
                "contact": "name@example.com",
                "content": "some_content",
            },
            NoneType,
            id="invalid_missing_contact_type",
        ),
        param({}, NoneType, id="invalid_empty_dict"),
    ],
)
def test_validate_user(user: dict[str, object], expected: type):
    result = validate_user(user)
    assert type(result) is expected
