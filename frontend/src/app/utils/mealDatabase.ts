// Common meals database with nutritional information
export interface MealOption {
  name: string;
  category: string;
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
}

export const commonMeals: MealOption[] = [
  // Breakfast
  { name: "Oatmeal with Berries", category: "Breakfast", calories: 350, protein: 12, carbs: 58, fat: 8 },
  { name: "Scrambled Eggs (2) with Toast", category: "Breakfast", calories: 320, protein: 18, carbs: 28, fat: 14 },
  { name: "Greek Yogurt with Granola", category: "Breakfast", calories: 280, protein: 15, carbs: 42, fat: 6 },
  { name: "Protein Pancakes (3)", category: "Breakfast", calories: 400, protein: 25, carbs: 50, fat: 10 },
  { name: "Avocado Toast", category: "Breakfast", calories: 340, protein: 10, carbs: 35, fat: 18 },
  { name: "Breakfast Burrito", category: "Breakfast", calories: 450, protein: 20, carbs: 45, fat: 20 },

  // Lunch
  { name: "Grilled Chicken Salad", category: "Lunch", calories: 450, protein: 35, carbs: 25, fat: 22 },
  { name: "Turkey Sandwich", category: "Lunch", calories: 420, protein: 28, carbs: 48, fat: 12 },
  { name: "Quinoa Bowl with Vegetables", category: "Lunch", calories: 380, protein: 14, carbs: 52, fat: 12 },
  { name: "Tuna Salad Wrap", category: "Lunch", calories: 390, protein: 26, carbs: 38, fat: 14 },
  { name: "Chicken Caesar Salad", category: "Lunch", calories: 520, protein: 38, carbs: 18, fat: 32 },
  { name: "Veggie Burger with Sweet Potato Fries", category: "Lunch", calories: 580, protein: 22, carbs: 72, fat: 24 },

  // Dinner
  { name: "Grilled Salmon with Broccoli", category: "Dinner", calories: 480, protein: 42, carbs: 18, fat: 28 },
  { name: "Chicken Breast with Rice and Vegetables", category: "Dinner", calories: 550, protein: 45, carbs: 58, fat: 12 },
  { name: "Beef Stir Fry", category: "Dinner", calories: 620, protein: 38, carbs: 52, fat: 28 },
  { name: "Pasta with Marinara and Turkey Meatballs", category: "Dinner", calories: 680, protein: 35, carbs: 78, fat: 24 },
  { name: "Grilled Steak with Asparagus", category: "Dinner", calories: 520, protein: 48, carbs: 12, fat: 32 },
  { name: "Shrimp Tacos (3)", category: "Dinner", calories: 450, protein: 28, carbs: 48, fat: 16 },

  // Snacks
  { name: "Apple with Peanut Butter", category: "Snack", calories: 200, protein: 7, carbs: 24, fat: 8 },
  { name: "Protein Shake", category: "Snack", calories: 180, protein: 25, carbs: 12, fat: 3 },
  { name: "Trail Mix (1/4 cup)", category: "Snack", calories: 160, protein: 5, carbs: 16, fat: 10 },
  { name: "Greek Yogurt", category: "Snack", calories: 140, protein: 14, carbs: 18, fat: 0 },
  { name: "Banana with Almond Butter", category: "Snack", calories: 210, protein: 6, carbs: 28, fat: 10 },
  { name: "Protein Bar", category: "Snack", calories: 190, protein: 20, carbs: 22, fat: 5 },
  { name: "Hummus with Carrots", category: "Snack", calories: 150, protein: 5, carbs: 18, fat: 6 },
  { name: "Cottage Cheese with Berries", category: "Snack", calories: 160, protein: 14, carbs: 20, fat: 3 },
];

export function searchMeals(query: string): MealOption[] {
  if (!query.trim()) return commonMeals;

  const lowerQuery = query.toLowerCase();
  return commonMeals.filter(meal =>
    meal.name.toLowerCase().includes(lowerQuery) ||
    meal.category.toLowerCase().includes(lowerQuery)
  );
}

export function getMealByName(name: string): MealOption | undefined {
  return commonMeals.find(meal => meal.name === name);
}
