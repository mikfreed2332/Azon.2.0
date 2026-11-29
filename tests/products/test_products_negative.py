import uuid
import pytest
from utils.data_generator import DataGenerator
from utils.marks import requires_admin, requires_manager

pytestmark = [
    pytest.mark.products,
    pytest.mark.regression,
    pytest.mark.negative
]
class TestProductsNegative:

    def test_get_nonexistent_product(self, api_manager):
        response = api_manager.products_api.get_product(
            uuid.uuid4(), expected_status=404)

        assert response.json()["error"]["code"] == "PRODUCT_NOT_FOUND"

    def test_delete_product_without_auth(self, api_manager, created_product):
        response = api_manager.products_api.delete_product(
            created_product["id"], expected_status=401)

        assert response.json()["error"]["code"] == "TOKEN_MISSING"

    @pytest.mark.roles
    @pytest.mark.usefixtures("authenticated_user")
    def test_delete_product_as_user(self, api_manager, created_product):
        response = api_manager.products_api.delete_product(created_product["id"],
                                                           expected_status=403)
        assert response.json()["error"]["code"] == "FORBIDDEN"

    @pytest.mark.roles
    @requires_manager
    def test_delete_product_as_manager(self, store_manager, created_product):
        response = store_manager.products_api.delete_product(
            created_product["id"], expected_status=403
        )

        assert response.json()["error"]["code"] == "FORBIDDEN"

    @requires_manager
    def test_create_product_with_existing_sku(self, store_manager, created_product):
        new_product = DataGenerator.generate_product_data(
            created_product["category_id"]
        )

        new_product["sku"] = created_product["sku"]

        response = store_manager.products_api.create_product(
            new_product, expected_status=409
        )

        assert response.json()["error"]["code"] == "SKU_EXISTS"
