"""
Tests for the Store API endpoints defined in the provided Swagger/OpenAPI
documentation.  These tests verify the behaviour of creating and
updating orders via the ``/store/order`` resources.
"""
from jsonschema import validate
import pytest
from hamcrest import assert_that, contains_string

import api_helpers
import schemas

@pytest.mark.parametrize(
    "status, expected_status_code",
    [
        ("available", 200),
        ("pending", 200),
        ("sold", 200),
        ("invalid_status", 400),
    ],
)
def test_patch_order_by_id(status: str, expected_status_code: int) -> None:
    """
    Create an order then update its status via PATCH.
    - Başta POST /store/order ile bir sipariş oluşturup order_id elde ediyoruz.
    - Sonra PATCH /store/order/{order_id} çağrısıyla status alanını güncelliyoruz.
    - Beklenen HTTP durum kodu ve mesaj kontrol ediliyor.
    """

    create_payload = {"pet_id": 1}
    create_resp = api_helpers.post_api_data("/store/order", create_payload)
    assert create_resp.status_code == 201
    order_data = create_resp.json()
    order_id = order_data.get("id")
    assert order_id, "Order creation did not return an 'id'"

    if hasattr(schemas, "order"):
        validate(instance=order_data, schema=schemas.order)

    update_payload = {"status": status}
    patch_endpoint = f"/store/order/{order_id}"
    patch_resp = api_helpers.patch_api_data(patch_endpoint, update_payload)
    assert patch_resp.status_code == expected_status_code

    if expected_status_code == 200:
        response_json = patch_resp.json()
        assert response_json.get("id") == order_id
        assert response_json.get("pet_id") == create_payload["pet_id"]
        assert response_json.get("status") == status
        assert response_json.get("message") == "Order and pet status updated successfully"
        if hasattr(schemas, "order"):
            validate(instance=response_json, schema=schemas.order)

    elif expected_status_code == 400:
        assert_that(patch_resp.text, contains_string("Invalid status"))

def test_patch_order_not_found() -> None:
    """Ensure PATCH returns 404 for non‑existent orders."""
    non_existent_order_id = "deadbeef"
    update_payload = {"status": "available"}
    patch_endpoint = f"/store/order/{non_existent_order_id}"
    patch_resp = api_helpers.patch_api_data(patch_endpoint, update_payload)
    assert patch_resp.status_code == 404
    assert_that(patch_resp.text, contains_string("Order not found"))
