from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="MacroMind Core Service", version="1.0.0")


class NutritionRequest(BaseModel):
    food_name: str
    quantity_g: float
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float


class NutritionResult(BaseModel):
    food_name: str
    quantity_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float


class WorkoutRequest(BaseModel):
    exercise_name: str
    weight_kg: float
    reps: int


class WorkoutResult(BaseModel):
    exercise_name: str
    weight_kg: float
    reps: int
    estimated_1rm: float


def calculate_nutrition(quantity_g: float, per_100g: float) -> float:
    return round((quantity_g / 100) * per_100g, 2)


def calculate_epley_1rm(weight_kg: float, reps: int) -> float:
    if reps == 1:
        return weight_kg
    return round(weight_kg * (1 + 0.0333 * reps), 2)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "core-service"}


@app.post("/nutrition/calculate", response_model=NutritionResult)
def calculate_meal_nutrition(request: NutritionRequest):
    if request.quantity_g <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than zero")
    return NutritionResult(
        food_name=request.food_name,
        quantity_g=request.quantity_g,
        calories=calculate_nutrition(request.quantity_g, request.calories_per_100g),
        protein_g=calculate_nutrition(request.quantity_g, request.protein_per_100g),
        carbs_g=calculate_nutrition(request.quantity_g, request.carbs_per_100g),
        fat_g=calculate_nutrition(request.quantity_g, request.fat_per_100g),
    )


@app.post("/strength/1rm", response_model=WorkoutResult)
def estimate_one_rep_max(request: WorkoutRequest):
    if request.weight_kg <= 0 or request.reps <= 0:
        raise HTTPException(status_code=400, detail="Weight and reps must be positive")
    return WorkoutResult(
        exercise_name=request.exercise_name,
        weight_kg=request.weight_kg,
        reps=request.reps,
        estimated_1rm=calculate_epley_1rm(request.weight_kg, request.reps),
    )
