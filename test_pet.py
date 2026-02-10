"""
Tests for the Pet Store API based on the provided Swagger/OpenAPI
documentation. These tests use the helper functions defined in
``api_helpers`` to issue HTTP requests and the JSON schemas in
``schemas.py`` to validate the structure of responses.  The goal of
these tests is to ensure that each endpoint behaves according to the
specification: returning the correct status codes, validating
payloads against the expected schemas and honouring query
parameters.

To run these tests install the dependencies listed in the project
``requirements.txt`` (pytest, requests, jsonschema, pytest‑html, etc.)
and run ``pytest`` from the command line.
"""

import pytest
from jsonschema import validate

import api_helpers
import schemas


def test_pet_schema() -> None:
    """Validate that fetching a single pet returns the correct schema.

    This test exercises the ``GET /pets/{pet_id}`` endpoint with a
    valid pet identifier. According to the API documentation, a
    successful lookup should return status code 200 and the body
    should conform to the ``schemas.pet`` JSON schema.
    """

    test_endpoint = "/pets/1"

    response = api_helpers.get_api_data(test_endpoint)

    # The swagger spec states that a successful GET by id returns
    # HTTP 200 and the full pet object in the body.
    assert response.status_code == 200

    # Validate the response JSON against the expected schema
    validate(instance=response.json(), schema=schemas.pet)


@pytest.mark.parametrize(
    "status",
    [
        # The Pet Store API recognises three standard statuses for
        # pets. These values correspond to those defined in the
        # PetStore example and are supported by the ``/pets/findByStatus``
        # endpoint.  Should the specification change to include
        # additional statuses, extend this list accordingly.
        "available",
        "pending",
        "sold",
    ],
)
def test_find_by_status_200(status: str) -> None:
    """Ensure that finding pets by status filters results correctly.

    For each defined status, the ``GET /pets/findByStatus`` endpoint
    should return a 200 response with a list of pets whose ``status``
    field matches the requested value. Each element of the response
    must validate against the ``schemas.pet`` JSON schema.
    """

    test_endpoint = "/pets/findByStatus"
    params = {"status": status}

    response = api_helpers.get_api_data(test_endpoint, params)

    # The specification defines a 200 response for successful queries
    # regardless of whether any pets match the supplied status
    assert response.status_code == 200

    # Parse the response payload. According to the API, this should be a
    # JSON array of pet objects.  Even if the list is empty the type
    # should still be list.
    body = response.json()
    assert isinstance(body, list), f"Expected list for response body, got {type(body).__name__}"

    for pet in body:
        # Each returned object must be a dictionary with a ``status`` field
        assert isinstance(pet, dict), f"Expected dict for pet object, got {type(pet).__name__}"
        assert pet.get("status") == status, f"Expected status '{status}' but got '{pet.get('status')}'"

        # Validate the structure of each pet against the schema
        validate(instance=pet, schema=schemas.pet)


@pytest.mark.parametrize(
    "pet_id",
    [
        # Use a handful of identifiers unlikely to exist to provoke a 404.
        # Negative numbers and zero are invalid according to the path
        # parameter definition, but the API should still respond with 404
        # for unknown resources.
        -1,
        0,
        9999,
    ],
)
def test_get_by_id_404(pet_id: int) -> None:
    """Verify that looking up a non‑existent pet returns a 404.

    The ``GET /pets/{pet_id}`` endpoint should respond with status
    code 404 when the requested pet cannot be found. This test
    exercises that behaviour by supplying a series of identifiers that
    are expected not to exist in the underlying data store.
    """

    test_endpoint = f"/pets/{pet_id}"

    response = api_helpers.get_api_data(test_endpoint)

    assert response.status_code == 404
