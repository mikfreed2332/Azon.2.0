import pytest

from data.users import UserData
from models.users import TokenPairResponse

pytestmark = [pytest.mark.auth, pytest.mark.contract]

def test_tokens_contract(api_manager, registered_user):
    credentials = UserData.login_data(registered_user.registration)
    response = api_manager.auth_api.login_user(credentials)
    tokens = TokenPairResponse.model_validate(response.json())

    assert tokens.token_type == "bearer"
    assert tokens.expires_in == 43200
    assert tokens.access_token.count(".") == 2