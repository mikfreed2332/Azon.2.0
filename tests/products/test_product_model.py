import uuid
import pytest

from pydantic import ValidationError
from models.products import ProductRequest
from utils.data_generator import DataGenerator

pytestmark = pytest.mark.products


def test_model_rejects_zero_price():
    product_request = DataGenerator.generate_product_data(uuid.uuid4())

    with pytest.raises(ValidationError) as error:
        ProductRequest.model_validate({**product_request.model_dump(), "price": 0})

    assert error.value.errors()[0]["type"] == "greater_than"

@pytest.mark.parametrize(
    "field, value, error_type",
    [
        ("sku", "AZ 001 c пробелами", "string_pattern_mismatch"),
        ("name", "", "string_too_short"),
        ("stock", -1, "greater_than_equal"),
        ("price", "1000001", "less_than_equal")
    ]
)

def test_model_rejects_bad_field(field, value, error_type):
    product_request = DataGenerator.generate_product_data(uuid.uuid4())
    data = product_request.model_dump()

    with pytest.raises(ValidationError) as error:
        ProductRequest.model_validate({**data, field: value})

    assert error.value.errors()[0]["type"] == error_type
    assert error.value.errors()[0]["loc"] == (field,)