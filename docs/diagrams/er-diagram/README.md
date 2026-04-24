# ER Diagram

![ER Diagram](er-diagram.png)

## Tables
- users
- user_profiles
- food_items
- meal_logs
- ai_predictions

## Relationships
- users 1:1 user_profiles
- users 1:N meal_logs
- users 1:N ai_predictions
- food_items 1:N meal_logs
