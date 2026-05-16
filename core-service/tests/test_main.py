import pytest
from fastapi.testclient import TestClient
from app.main import app, calculate_nutrition, calculate_epley_1rm

client = TestClient(app)


# Unit tests — core calculation functions

def test_nutrition_calculation_standard():
    result = calculate_nutrition(quantity_g=200, per_100g=52.0)
    assert result == 104.0


def test_nutrition_calculation_partial_serving():
    result = calculate_nutrition(quantity_g=150, per_100g=4.0)
    assert result == 6.0


def test_epley_1rm_multiple_reps():
    result = calculate_epley_1rm(weight_kg=100, reps=5)
    assert result == round(100 * (1 + 0.0333 * 5), 2)


def test_epley_1rm_single_rep():
    result = calculate_epley_1rm(weight_kg=120, reps=1)
    assert result == 120.0


def test_epley_1rm_increases_with_reps():
    result_5 = calculate_epley_1rm(weight_kg=80, reps=5)
    result_10 = calculate_epley_1rm(weight_kg=80, reps=10)
    assert result_10 > result_5


# Integration tests — API endpoints

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_nutrition_endpoint_valid_input():
    payload = {
        "food_name": "Chicken Breast",
        "quantity_g": 200,
        "calories_per_100g": 165,
        "protein_per_100g": 31,
        "carbs_per_100g": 0,
        "fat_per_100g": 3.6,
    }
    response = client.post("/nutrition/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["calories"] == 330.0
    assert data["protein_g"] == 62.0


def test_nutrition_endpoint_invalid_quantity():
    payload = {
        "food_name": "Rice",
        "quantity_g": -50,
        "calories_per_100g": 130,
        "protein_per_100g": 2.7,
        "carbs_per_100g": 28,
        "fat_per_100g": 0.3,
    }
    response = client.post("/nutrition/calculate", json=payload)
    assert response.status_code == 400


def test_strength_endpoint_valid_input():
    payload = {"exercise_name": "Bench Press", "weight_kg": 100, "reps": 5}
    response = client.post("/strength/1rm", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["estimated_1rm"] > 100.0


def test_strength_endpoint_invalid_weight():
    payload = {"exercise_name": "Squat", "weight_kg": 0, "reps": 5}
    response = client.post("/strength/1rm", json=payload)
    assert response.status_code == 400
