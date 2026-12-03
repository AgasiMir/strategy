from contextlib import AbstractContextManager
from contextlib import nullcontext as does_not_raise

from pydantic import ValidationError
from pytest import mark, param, raises

from src.user_schema import ContactType, User


@mark.parametrize(
    "name, contact_type, contact, content, exc",
    [
        # ---------- valid: telegram ----------
        param(
            "Jhon",
            "telegram",
            "12345",
            "some_content",
            does_not_raise(),
            id="valid_telegram_user",
        ),
        param(
            "Jack",
            "telegram",
            12345,
            "some_content",
            does_not_raise(),
            id="valid_telegram_int_contact",
        ),
        param(
            "Group",
            "telegram",
            "-1001234567890",
            "some_content",
            does_not_raise(),
            id="valid_telegram_negative_id_group",
        ),
        param(
            "Bot",
            "telegram",
            "0",
            "some_content",
            does_not_raise(),
            id="valid_telegram_zero_id",
        ),
        param(
            "Jack",
            "telegram",
            "00012345",
            "some_content",
            does_not_raise(),
            id="valid_telegram_leading_zeros",
        ),
        # ---------- valid: email ----------
        param(
            "Jane",
            "email",
            "jane@example.com",
            "some_content",
            does_not_raise(),
            id="valid_email_user",
        ),
        param(
            "Jane",
            "email",
            "jane+news@example.com",
            "some_content",
            does_not_raise(),
            id="valid_email_with_plus_tag",
        ),
        param(
            "Jane",
            "email",
            "jane@mail.example.co.uk",
            "some_content",
            does_not_raise(),
            id="valid_email_subdomain",
        ),
        param(
            "Jane",
            "email",
            "JANE@EXAMPLE.COM",
            "some_content",
            does_not_raise(),
            id="valid_email_uppercase",
        ),
        # ---------- valid: boundary values ----------
        param(
            "J",
            "email",
            "j@example.com",
            "x",
            does_not_raise(),
            id="valid_min_length_name_and_content",
        ),
        param(
            "Jhon",
            ContactType.TELEGRAM,
            "12345",
            "some_content",
            does_not_raise(),
            id="valid_contact_type_as_enum",
        ),
        # ---------- invalid: telegram contact ----------
        param(
            "Jhon",
            "telegram",
            "hello",
            "some_content",
            raises(ValidationError),
            id="invalid_telegram_user_with_invalid_contact",
        ),
        param(
            "Jhon",
            "telegram",
            "12.5",
            "some_content",
            raises(ValidationError),
            id="invalid_telegram_float_contact",
        ),
        param(
            "Jhon",
            "telegram",
            "",
            "some_content",
            raises(ValidationError),
            id="invalid_telegram_empty_contact",
        ),
        param(
            "Jhon",
            "telegram",
            None,
            "some_content",
            raises(ValidationError),
            id="invalid_telegram_none_contact",
        ),
        # ---------- invalid: email contact ----------
        param(
            "WrongUser",
            "email",
            "nameexample.com",
            "some_content",
            raises(ValidationError),
            id="invalid_email_missing_at_sign",
        ),
        param(
            "WrongUser",
            "email",
            "98765432",
            "some_content",
            raises(ValidationError),
            id="invalid_email_numeric_contact",
        ),
        param(
            "WrongUser",
            "email",
            98765432,
            "some_content",
            raises(ValidationError),
            id="invalid_email_int_contact",
        ),
        param(
            "WrongUser",
            "email",
            "name@example",
            "some_content",
            raises(ValidationError),
            id="invalid_email_no_tld",
        ),
        param(
            "WrongUser",
            "email",
            "name@localhost",
            "some_content",
            raises(ValidationError),
            id="invalid_email_localhost",
        ),
        param(
            "WrongUser",
            "email",
            "@example.com",
            "some_content",
            raises(ValidationError),
            id="invalid_email_empty_local_part",
        ),
        param(
            "WrongUser",
            "email",
            "name@@example.com",
            "some_content",
            raises(ValidationError),
            id="invalid_email_double_at_sign",
        ),
        # ---------- invalid: contact_type ----------
        param(
            "WrongUser",
            "telegrammm",
            "98765432",
            "some_content",
            raises(ValidationError),
            id="invalid_unknown_contact_type",
        ),
        param(
            "WrongUser",
            None,
            "98765432",
            "some_content",
            raises(ValidationError),
            id="invalid_none_contact_type",
        ),
        # ---------- invalid: required fields / min_length ----------
        param(
            "",
            "email",
            "jane@example.com",
            "some_content",
            raises(ValidationError),
            id="invalid_empty_name",
        ),
        param(
            "Jhon",
            "email",
            "jane@example.com",
            "",
            raises(ValidationError),
            id="invalid_empty_content",
        ),
        param(
            None,
            "email",
            "jane@example.com",
            "some_content",
            raises(ValidationError),
            id="invalid_none_name",
        ),
        param(
            "Jhon",
            "email",
            "jane@example.com",
            None,
            raises(ValidationError),
            id="invalid_none_content",
        ),
    ],
)
def test_user_schema(
    name: str,
    contact: str | int,
    contact_type: ContactType | str,
    content: str,
    exc: AbstractContextManager[object],
):
    with exc:
        User.model_validate(
            {
                "name": name,
                "contact": contact,
                "contact_type": contact_type,
                "content": content,
            }
        )
