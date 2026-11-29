import pytest
from config.credentials import ADMIN_INVITE_CODE, MANAGER_INVITE_CODE

requires_admin = pytest.mark.skipif(
    not ADMIN_INVITE_CODE,
    reason="В .env отсутствует ADMIN_INVITE_CODE")

requires_manager = pytest.mark.skipif(
    not MANAGER_INVITE_CODE,
    reason="В .env отсутствует MANAGER_INVITE_CODE")