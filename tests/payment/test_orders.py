import pytest

pytestmark = [
    pytest.mark.payment,
    pytest.mark.regression
]


class TestOrders:

    @pytest.mark.usefixtures("authenticated_user")
    @pytest.mark.smoke
    def test_new_user_has_no_orders(self, api_manager):
        response = api_manager.payment_api.get_orders()

        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []
