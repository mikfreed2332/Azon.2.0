import pytest

from models.products import ProductsPage, ProductResponse
from utils.marks import requires_manager
from utils.data_generator import DataGenerator

pytestmark = [
    pytest.mark.products,
    pytest.mark.regression
]


class TestProducts:

    @pytest.mark.smoke
    def test_get_products_returns_paginated_catalog(self, api_manager):
        response = api_manager.products_api.get_products()

        page = ProductsPage.model_validate(response.json())
        assert page.total > 0
        assert len(page.items) <= page.size

    def test_products_price_filter(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"price_min": 5000, "size": 100}
        )

        page = ProductsPage.model_validate(response.json())
        assert page.items, "Ожидали хотя бы один товар дороже 5000"
        for product in page.items:
            assert product.price >= 5000

    def test_get_product_by_id(self, api_manager):
        response = api_manager.products_api.get_products()
        page = ProductsPage.model_validate(response.json())
        product_id = page.items[0].id

        response = api_manager.products_api.get_product(product_id)
        product = ProductResponse.model_validate(response.json())
        assert product.id == product_id

    @requires_manager
    def test_create_product(self, store_manager, admin_manager, category_id):
        product_data = DataGenerator.generate_product_data(category_id)
        response = store_manager.products_api.create_product(product_data)
        data = response.json()

        try:
            product = ProductResponse.model_validate(data)

            assert product.name == product_data.name
            assert product.sku == product_data.sku
            assert product.price == product_data.price
            assert product.stock == product_data.stock
            assert product.category_id == product_data.category_id
            assert product.is_available is True

        finally:
            if "id" in data:
                admin_manager.products_api.delete_product(data["id"])

    @requires_manager
    def test_update_product(self, store_manager, created_product):
        update_data = {"name": "Updated product name"}

        response = store_manager.products_api.update_product(
            update_data, created_product.id)

        updated_product = ProductResponse.model_validate(response.json())

        assert updated_product.id == created_product.id
        assert updated_product.name == update_data["name"]

    def test_update_price(self, admin_manager, created_product):
        new_price = DataGenerator.price_data(current_price=created_product.price)

        response = admin_manager.products_api.update_price(created_product.id, new_price)
        updated_product = ProductResponse.model_validate(response.json())

        assert updated_product.id == created_product.id
        assert updated_product.price == new_price.price

    def test_delete_product(self, admin_manager, category_id):
        new_product = DataGenerator.generate_product_data(category_id)

        response = admin_manager.products_api.create_product(new_product)
        created = ProductResponse.model_validate(response.json())

        admin_manager.products_api.delete_product(created.id)

        response = admin_manager.products_api.get_product(created.id)
        deleted_product = ProductResponse.model_validate(response.json())
        assert deleted_product.is_available is False

    @pytest.mark.xfail(reason="AZON-142: фильтр in_stock=false не отбирает товары без остатка",
                       strict=True)
    def test_filter_out_of_stock(self, api_manager):
        response = api_manager.products_api.get_products(
            params={"in_stock": False, "size": 100}
        )

        page = ProductsPage.model_validate(response.json())
        assert all(item.stock == 0 for item in page.items)
