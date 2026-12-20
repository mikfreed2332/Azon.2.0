import pytest

from utils.data_generator import DataGenerator
from utils.marks import requires_admin, requires_db

pytestmark = [
    pytest.mark.db,
    pytest.mark.payment,
    requires_db,
    requires_admin,
]


def test_order_and_items_are_saved_in_db(created_order, created_product, db):
    order = db.payment.get_order(created_order["id"])

    assert order is not None
    assert order["status"] == "AWAITING_PAYMENT"
    assert order["total_amount"] == created_product.price

    items = db.payment.get_order_items(order["id"])

    assert len(items) == 1
    assert items[0]["product_id"] == created_product.id
    assert items[0]["quantity"] == 1
    assert items[0]["subtotal"] == created_product.price


def test_order_item_keeps_price_snapshot(
        admin_manager, created_order, created_product, db
):
    new_price = DataGenerator.price_data(
        current_price=created_product.price
    )

    admin_manager.products_api.update_price(created_product.id, new_price)

    product_row = db.product.get_product(created_product.id)
    item = db.payment.get_order_items(created_order["id"])[0]

    assert product_row["price"] == new_price.price
    assert item["unit_price"] == created_product.price


def test_checkout_reserves_stock(created_order, created_product, db):
    row = db.product.get_product(created_product.id)

    assert row is not None
    assert row["stock"] == created_product.stock - 1
