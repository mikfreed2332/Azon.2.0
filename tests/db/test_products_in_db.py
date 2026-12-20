import pytest

from utils.data_generator import DataGenerator
from utils.marks import requires_db, requires_admin

pytestmark = [
    pytest.mark.db,
    pytest.mark.products,
    requires_db,
    requires_admin,
]


def test_created_product_is_saved_in_db(created_product, db):
    row = db.product.get_product(created_product.id)

    assert row is not None
    assert row["sku"] == created_product.sku
    assert row["price"] == created_product.price
    assert row["stock"] == created_product.stock
    assert row["deleted_at"] is None
    assert row["is_seed"] is False


def test_product_author_lives_in_another_database(created_product, db):
    product = db.product.get_product(created_product.id)

    assert product is not None

    author = db.auth.get_user(product["created_by"])

    assert author is not None
    assert author["role"] in ("MANAGER", "ADMIN")


def test_deleted_product_stays_in_db(
        api_manager, admin_manager, category_id, db
):
    product_data = DataGenerator.generate_product_data(category_id)
    response = admin_manager.products_api.create_product(product_data)
    product_id = response.json()["id"]

    admin_manager.products_api.delete_product(product_id)

    api_manager.products_api.get_product(
        product_id, expected_status=404
    )

    row = db.product.get_product(product_id)

    assert row is not None
    assert row["deleted_at"] is not None

def test_price_update_changes_only_price(admin_manager, created_product, db):
    before = db.product.get_product(created_product.id)

    new_price = DataGenerator.price_data(
        current_price=created_product.price
    )

    admin_manager.products_api.update_price(created_product.id, new_price)

    after = db.product.get_product(created_product.id)

    assert after["price"] == new_price.price
    assert after["updated_at"] > before["updated_at"]

    unchanged = (
        "sku", "name", "description", "stock",
        "category_id", "created_by", "deleted_at"
    )

    for field in unchanged:
        assert after[field] == before[field], f"Изменилось поле {field}"

