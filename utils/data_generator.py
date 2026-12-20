import random
import uuid

from uuid import UUID
from decimal import Decimal
from models.products import CartItemAddRequest, ProductPriceUpdateRequest
from decimal import Decimal
from faker import Faker
from models.products import ProductRequest

fake = Faker("en_US")


class DataGenerator:

    @staticmethod
    def generate_email():
        return f"student-{uuid.uuid4().hex[:8]}@example.com"

    @staticmethod
    def generate_password():
        return fake.password(length=12)

    @staticmethod
    def generate_full_name():
        return fake.name()

    @staticmethod
    def generate_product_data(category_id) -> ProductRequest:
        return ProductRequest(
            name=f"Test Product {DataGenerator.generate_full_name()}",
            description=f"Description for {DataGenerator.generate_full_name()}",
            sku=f"SKU-{uuid.uuid4().hex[:8]}",
            price=Decimal(str(round(random.uniform(100, 5000), 2))),
            stock=random.randint(1, 100),
            category_id=category_id
        )

    @staticmethod
    def cart_item_data(product_id: UUID, quantity: int = 1) -> CartItemAddRequest:
        return CartItemAddRequest(
            product_id=product_id,
            quantity=quantity,
        )

    @staticmethod
    def price_data(
            current_price: Decimal | str | None = None,
    ) -> ProductPriceUpdateRequest:
        price = Decimal("19990.00")

        if current_price is not None and Decimal(str(current_price)) == price:
            price = Decimal("19991.00")

        return ProductPriceUpdateRequest(price=price)
