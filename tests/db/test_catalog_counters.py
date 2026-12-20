import pytest

from utils.data_generator import DataGenerator
from utils.marks import requires_admin, requires_db

pytestmark = [
    pytest.mark.db,
    pytest.mark.products,
    requires_db,
    requires_admin,
]


def test_new_product_increases_category_counter(admin_manager, category_id, db):
    before = db.product.count_active_products(category_id)

    data = DataGenerator.generate_product_data(category_id)
    response = admin_manager.products_api.create_product(data)
    product_id = response.json()["id"]

    try:
        assert db.product.count_active_products(category_id) == before + 1
    finally:
        admin_manager.products_api.delete_product(product_id)

    assert db.product.count_active_products(category_id) == before
