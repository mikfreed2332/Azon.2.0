import pytest

from utils.marks import requires_manager, requires_admin
from decimal import Decimal
from tests.conftest import store_manager
from utils.data_generator import DataGenerator

pytestmark = [
    pytest.mark.products,
    pytest.mark.regression
]
class TestProducts:

    @pytest.mark.smoke
    def test_get_products_returns_paginated_catalog(self, api_manager):
        response = api_manager.products_api.get_products()

        data = response.json()
        assert data["total"] > 0
        assert len(data["items"]) <= data["size"]

    def test_products_price_filter(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"price_min": 5000, "size": 100}
        )

        products = response.json()["items"]
        assert products, "Ожидали хотя бы один товар дороже 5000"
        for product in products:
            assert Decimal(product["price"]) >= 5000

    def test_get_product_by_id(self, api_manager):
        products = api_manager.products_api.get_products().json()["items"]
        product_id = products[0]["id"]

        response = api_manager.products_api.get_product(product_id)
        assert response.json()["id"] == product_id

    @requires_manager
    def test_create_product(self, store_manager, admin_manager, category_id):
        product_data = DataGenerator.generate_product_data(category_id)
        product = store_manager.products_api.create_product(product_data).json()
        try:
            assert "id" in product
            assert product["sku"] == product_data["sku"]
            assert product["category_id"] == category_id

        finally:
            if "id" in product:
                admin_manager.products_api.delete_product(product["id"])

    @requires_manager
    def test_update_product(self, store_manager, created_product):
        update_data = {"name": "Updated product name"}

        response = store_manager.products_api.update_product(
            update_data, created_product["id"])

        updated_product = response.json()

        assert updated_product["id"] == created_product["id"]
        assert updated_product["name"] == update_data["name"]

    def test_update_price(self, admin_manager, created_product):
        new_price = 6999

        response = admin_manager.products_api.update_price(created_product["id"], new_price)
        updated_product = response.json()

        assert updated_product["id"] == created_product["id"]
        assert Decimal(updated_product["price"]) == Decimal(str(new_price))

    def test_delete_product(self, admin_manager, category_id):
        new_product = DataGenerator.generate_product_data(category_id)

        response = admin_manager.products_api.create_product(new_product)
        created = response.json()
        admin_manager.products_api.delete_product(created["id"], )

        response = admin_manager.products_api.get_product(created["id"])

        assert response.json()["is_available"] is False

    @pytest.mark.xfail(reason="AZON-142: фильтр in_stock=false не отбирает товары без остатка",
    strict = True)

    def test_filter_out_of_stock(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"in_stock": False, "size": 100}
        )
        items = response.json()["items"]
        assert all(item["stock"] == 0 for item in items)