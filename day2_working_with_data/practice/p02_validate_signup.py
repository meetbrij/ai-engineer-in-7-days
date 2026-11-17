"""P02 - Validate a Sign-up Form  [Easy]

Original problem (not from LeetCode).

A SaaS sign-up endpoint receives a dict of form fields. Validate it and
report ALL problems at once.

validate_signup(data) returns a clean dict {"email", "age", "plan"} (never
the password), or raises SignupError (defined below) whose .errors is a
dict {field: message}. Check every field, then raise once if anything failed.

  email     required. Strip and lower-case it. Valid if it has exactly one "@",
            text before it, and a domain after it that contains a "." that is
            neither its first nor its last character.
            Messages: "required" / "invalid email"
  password  required, at least 8 characters, and must contain at least one
            letter and one digit.
            Messages: "required" / "too short" / "needs a letter and a digit"
  age       int, or a string of digits like "29" (no decimals);
            must be 13 to 120 inclusive.
            Messages: "required" / "must be a whole number" /
                      "must be between 13 and 120"
  plan      optional, default "free". One of "free", "pro", "team" (case-insensitive,
            store lower-case). Message: "unknown plan"

Concepts: validation, collecting errors, custom exception with attributes.

Run the tests:
    uv run pytest day2_working_with_data/practice/p02_validate_signup.py
"""

import pytest


class SignupError(Exception):
    def __init__(self, errors: dict[str, str]):
        super().__init__(f"{len(errors)} invalid field(s): {', '.join(errors)}")
        self.errors = errors


def parse_age(age_value):
    if age_value is None:
        return None
    elif age_value is False or age_value is True:
        return False
    try:
        return int(age_value)
    except (ValueError, TypeError):
        return False


def validate_signup(datum: dict) -> dict:
    errors = {}
    data = datum.copy()
    passwd = datum.get("password")
    print("pw<: ", passwd)
    plan = datum.get("plan")

    data.pop("password", None)
    print("pw>: ", passwd)
    if plan is None:
        data["plan"] = "free"
    else:
        data["plan"] = plan.lower().strip()

    email = datum.get("email").strip().lower()
    data["email"] = email
    if not email or len(email) == 0:
        errors["email"] = "required"
    elif email.count("@") != 1:
        errors["email"] = "invalid email"
    else:
        local_part, domain_part = email.split("@")
        if not local_part:
            errors["email"] = "invalid email"
        if "." not in domain_part:
            errors["email"] = "invalid email"
        if domain_part.startswith(".") or domain_part.endswith("."):
            errors["email"] = "invalid email"
    age = parse_age(datum.get("age"))
    # data.age = age
    data["age"] = age
    print("age: ", age, type(age))
    if age is not None:
        if age == 0:
            errors["age"] = "required"
            print("age is zero")
        elif age <= 12 or age >= 121:
            errors["age"] = "must be between 13 and 120"
            print("age not in range")
        if isinstance(age, bool):
            errors["age"] = "must be a whole number"
    else:
        errors["age"] = "required"

    if passwd is None:
        errors["password"] = "required"
        print("password is none")
    elif len(passwd) < 8:
        errors["password"] = "too short"
        print("password is short")
    else:
        has_alpha = any(char.isalpha() for char in passwd)
        has_numeric = any(char.isdigit() for char in passwd)
        has_both = has_alpha and has_numeric
        if not has_both:
            errors["password"] = "needs a letter and a digit"
            # print("password is not alnum")
        # print("password is out of scope;", passwd)
        # print("abcdefgh".isalnum(), "abcdef21".isalnum(), "3423243421".isalnum())
    if plan is not None:
        if plan.strip().lower() not in {"free", "pro", "team"}:
            errors["plan"] = "unknown plan"
    if errors:
        raise SignupError(errors)

    print("in validate signup: ", data)
    return data


# --- Tests: don't edit below this line ---------------------------------------

VALID = {"email": " Asha@Example.COM ", "password": "s3cretpass", "age": "29"}

print(validate_signup(VALID))


def test_valid_signup_is_cleaned():
    assert validate_signup(VALID) == {
        "email": "asha@example.com",
        "age": 29,
        "plan": "free",
    }


def test_plan_is_normalised():
    assert validate_signup({**VALID, "plan": " PRO "})["plan"] == "pro"
    assert validate_signup({**VALID, "age": 13})["age"] == 13


def test_all_errors_reported_together():
    with pytest.raises(SignupError) as info:
        validate_signup({"email": "nope", "password": "short1", "plan": "gold"})
    assert info.value.errors == {
        "email": "invalid email",
        "password": "too short",
        "age": "required",
        "plan": "unknown plan",
    }
    assert "4 invalid field(s)" in str(info.value)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("email", "", "required"),
        ("email", "a@b", "invalid email"),
        ("email", "a@@b.com", "invalid email"),
        ("email", "@b.com", "invalid email"),
        ("email", "a@.com", "invalid email"),
        ("email", "a@b.", "invalid email"),
        ("password", None, "required"),
        ("password", "abcdefgh", "needs a letter and a digit"),
        ("password", "12345678", "needs a letter and a digit"),
        ("age", "29.5", "must be a whole number"),
        ("age", "twelve", "must be a whole number"),
        ("age", True, "must be a whole number"),
        ("age", 12, "must be between 13 and 120"),
        ("age", "121", "must be between 13 and 120"),
    ],
)
def test_single_field_errors(field, value, message):
    with pytest.raises(SignupError) as info:
        validate_signup({**VALID, field: value})
    assert info.value.errors == {field: message}


def test_password_is_never_returned():
    assert "password" not in validate_signup(VALID)
