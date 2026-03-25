import math

import pytest

from app import app, validate_input_request_fields


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_validate_input_request_fields_returns_true_for_missing_data():
    assert validate_input_request_fields(None, ["number_1", "number_2"])
    assert validate_input_request_fields({}, ["number_1", "number_2"])
    assert validate_input_request_fields({"number_1": 1}, ["number_1", "number_2"])


def test_validate_input_request_fields_returns_false_for_valid_data():
    assert not validate_input_request_fields({"number_1": 1, "number_2": 2}, ["number_1", "number_2"])


def test_healthcheck_endpoint(client):
    response = client.get("/api/test")

    assert response.status_code == 200
    assert response.get_json() == {"message": "Hello World!"}


@pytest.mark.parametrize(
    "endpoint,payload,expected",
    [
        ("/api/add", {"number_1": 10, "number_2": 2}, 12.0),
        ("/api/subtract", {"number_1": 10, "number_2": 2}, 8.0),
        ("/api/multiply", {"number_1": 10, "number_2": 2}, 20.0),
        ("/api/divide", {"number_1": 10, "number_2": 2}, 5.0),
    ],
)
def test_basic_operations(client, endpoint, payload, expected):
    response = client.post(endpoint, json=payload)

    assert response.status_code == 200
    assert response.get_json()["result"] == expected


def test_add_returns_400_for_invalid_payload(client):
    response = client.post("/api/add", json={"number_1": 10})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Invalid input"}


def test_divide_returns_400_for_division_by_zero(client):
    response = client.post("/api/divide", json={"number_1": 10, "number_2": 0})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Division by zero"}


def test_square_root_success(client):
    response = client.post("/api/sqrt", json={"number": 16})

    assert response.status_code == 200
    assert response.get_json()["result"] == 4.0


def test_square_root_negative_returns_400(client):
    response = client.post("/api/sqrt", json={"number": -16})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Cannot calculate square root of a negative number"}


def test_power_success(client):
    response = client.post("/api/power", json={"base": 2, "exponent": 3})

    assert response.status_code == 200
    assert response.get_json()["result"] == 8.0


@pytest.mark.parametrize(
    "function_name,angle,expected",
    [
        ("sin", 30, 0.5),
        ("cos", 60, 0.5),
        ("tan", 45, 1.0),
    ],
)
def test_trigonometric_functions(client, function_name, angle, expected):
    response = client.post("/api/trig", json={"function": function_name, "angle": angle})

    assert response.status_code == 200
    assert response.get_json()["result"] == pytest.approx(expected, rel=1e-9)


def test_trigonometric_invalid_function_returns_400(client):
    response = client.post("/api/trig", json={"function": "invalid", "angle": 45})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Invalid trigonometric function"}


def test_logarithm_with_default_base(client):
    response = client.post("/api/log", json={"number": math.e})

    assert response.status_code == 200
    assert response.get_json()["result"] == pytest.approx(1.0, rel=1e-9)


def test_logarithm_with_custom_base(client):
    response = client.post("/api/log", json={"number": 100, "base": 10})

    assert response.status_code == 200
    assert response.get_json()["result"] == pytest.approx(2.0, rel=1e-9)


def test_logarithm_non_positive_number_returns_400(client):
    response = client.post("/api/log", json={"number": 0})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Cannot calculate logarithm of a non-positive number"}
