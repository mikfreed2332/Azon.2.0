import pytest

from utils.marks import requires_db

pytestmark = [
    pytest.mark.db,
    pytest.mark.auth,
    requires_db,
]

def test_registered_user_is_saved_in_db(registered_user, db):
    email = registered_user.profile.email
    row = db.auth.get_user_by_email(email)

    assert row is not None
    assert row["id"] == registered_user.profile.id
    assert row["full_name"] == registered_user.registration.full_name
    assert row["role"] == "USER"
    assert row["is_active"] is True
    assert row["is_seed"] is False


def test_user_password_is_hashed(registered_user, db):
    email = registered_user.profile.email
    row = db.auth.get_user_by_email(email)

    assert row is not None
    assert row["password_hash"] != registered_user.registration.password
    assert row["password_hash"].startswith("$2b$")

def test_email_column_is_case_insensitive(registered_user, db):
    email = registered_user.profile.email.upper()
    row = db.auth.get_user_by_email(email)

    assert row is not None
    assert row["id"] == registered_user.profile.id