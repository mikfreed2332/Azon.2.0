import pytest

from data.users import UserData
from models.users import Role, UserResponse

pytestmark = [
    pytest.mark.auth,
    pytest.mark.regression
]


class TestAuth:

    @pytest.mark.smoke
    def test_register_and_login(self, api_manager):
        user_data = UserData.registration_data()

        register_response = api_manager.auth_api.register_user(user_data)
        user = UserResponse.model_validate(register_response.json())
        assert user.role is Role.USER

        api_manager.auth_api.authenticate((user_data.email, user_data.password))

        me_response = api_manager.user_api.get_user_info()
        me = UserResponse.model_validate(me_response.json())
        assert me.email == user_data.email

    @pytest.mark.negative
    def test_register_with_existing_email(self, api_manager, registered_user):
        user_data = UserData.registration_data().model_copy(
            update={"email": registered_user.registration.email}
        )

        response = api_manager.auth_api.register_user(user_data, expected_status=409)
        assert response.json()["error"]["code"] == "EMAIL_EXISTS"

    @pytest.mark.negative
    def test_login_with_wrong_password(self, api_manager, registered_user):
        credentials = UserData.login_data(
            registered_user.registration
        ).model_copy(update={"password": "definitely-wrong-password"})

        response = api_manager.auth_api.login_user(
            credentials, expected_status=401
        )
        assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"