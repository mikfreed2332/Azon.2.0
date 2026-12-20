import pytest
import requests

from utils.marks import requires_admin
from config.credentials import MANAGER_INVITE_CODE, ADMIN_INVITE_CODE
from api.api_manager import ApiManager
from data.users import UserData
from utils.data_generator import DataGenerator
from models.users import RegisteredUser, UserResponse
from models.products import ProductResponse
from db.db_manager import DBManager


@pytest.fixture(scope="function")
def api_manager():
    session = requests.Session()
    yield ApiManager(session)
    session.close()


@pytest.fixture()
def registered_user(api_manager) -> RegisteredUser:
    user_data = UserData.registration_data()
    response = api_manager.auth_api.register_user(user_data)
    return RegisteredUser(
        registration=user_data,
        profile=UserResponse.model_validate(response.json())
    )


@pytest.fixture(scope="function")
def authenticated_user(api_manager, registered_user) -> RegisteredUser:
    api_manager.auth_api.authenticate(registered_user.credentials)
    return registered_user


@pytest.fixture()
def registered_manager(api_manager) -> RegisteredUser:
    manager_data = UserData.registration_data(invite_code=MANAGER_INVITE_CODE)
    response = api_manager.auth_api.register_user(manager_data)
    return RegisteredUser(
        registration=manager_data,
        profile=UserResponse.model_validate(response.json())
    )


@pytest.fixture()
def registered_admin(api_manager) -> RegisteredUser:
    admin_data = UserData.registration_data(invite_code=ADMIN_INVITE_CODE)
    response = api_manager.auth_api.register_user(admin_data)
    return RegisteredUser(
        registration=admin_data,
        profile=UserResponse.model_validate(response.json())
    )


@pytest.fixture()
def authenticated_manager(api_manager, registered_manager) -> RegisteredUser:
    api_manager.auth_api.authenticate(registered_manager.credentials)
    return registered_manager


@pytest.fixture()
def authenticated_admin(api_manager, registered_admin) -> RegisteredUser:
    api_manager.auth_api.authenticate(registered_admin.credentials)
    return registered_admin


@pytest.fixture()
def created_product(admin_manager, category_id):
    product_data = DataGenerator.generate_product_data(category_id)
    response = admin_manager.products_api.create_product(product_data)
    product = ProductResponse.model_validate(response.json())

    yield product

    admin_manager.products_api.delete_product(product.id)


def _manager_with_role(invite_code):
    session = requests.Session()
    manager = ApiManager(session)
    user_data = UserData.registration_data(invite_code=invite_code)

    manager.auth_api.register_user(user_data)
    manager.auth_api.authenticate((user_data.email, user_data.password))
    return manager, session


@pytest.fixture(scope="session")
def admin_manager():
    manager, session = _manager_with_role(invite_code=ADMIN_INVITE_CODE)
    yield manager
    session.close()


@pytest.fixture(scope="function")
def store_manager():
    manager, session = _manager_with_role(invite_code=MANAGER_INVITE_CODE)
    yield manager
    session.close()


@pytest.fixture(scope="session")
def category_id():
    session = requests.Session()
    manager = ApiManager(session)
    categories = manager.categories_api.get_categories().json()
    session.close()
    return categories[0]["id"]


def pytest_collection_modifyitems(items):
    for item in items:
        if "admin_manager" in item.fixturenames:
            item.add_marker(requires_admin)


@pytest.fixture(scope="session")
def db():
    manager = DBManager()
    yield manager
    manager.close()


@pytest.fixture()
def created_order(api_manager, authenticated_user, created_product):
    cart_data = DataGenerator.cart_item_data(created_product.id)

    api_manager.cart_api.add_item(cart_data)
    response = api_manager.payment_api.checkout()
    order = response.json()

    yield order

    api_manager.payment_api.cancel_order(order["id"])