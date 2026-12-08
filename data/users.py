from utils.data_generator import DataGenerator
from models.users import RegisterRequest, LoginRequest, ChangePasswordRequest


class UserData:
    
    """Object Mother для тел запроса Auth API."""

    @staticmethod
    def registration_data(invite_code: str | None = None) -> RegisterRequest:
        return RegisterRequest(
            email=DataGenerator.generate_email(),
            password=DataGenerator.generate_password(),
            full_name=DataGenerator.generate_full_name(),
            invite_code=invite_code
        )

    @staticmethod
    def login_data(user_data: RegisterRequest) -> LoginRequest:
        return LoginRequest(
            email=user_data.email,
            password=user_data.password
        )

    @staticmethod
    def update_profile_data() -> dict:
        return {"full_name": DataGenerator.generate_full_name()}

    @staticmethod
    def change_password_data(user_data: RegisterRequest, new_password: str) -> ChangePasswordRequest:
        return ChangePasswordRequest(
            old_password=user_data.password,
            new_password=new_password
        )
