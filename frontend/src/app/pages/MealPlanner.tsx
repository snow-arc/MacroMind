import { useState, useEffect } from "react";
import { Plus, Trash2, Sparkles, CalendarDays, Wand2 } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import { getProfile } from "../utils/storage";
import { getMealByName } from "../utils/mealDatabase";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

interface MealPlan {
  id: string;
  day: string;
  mealType: 'breakfast' | 'lunch' | 'dinner' | 'snack';
  name: string;
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
  ingredients: string[];
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const MEAL_TYPES = ['breakfast', 'lunch', 'dinner', 'snack'] as const;

export function MealPlanner() {
  const [mealPlans, setMealPlans] = useState<MealPlan[]>([]);
  const [selectedDay, setSelectedDay] = useState(DAYS[0]);
  const [showAddMeal, setShowAddMeal] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState<MealPlan[]>([]);
  const [isSuggesting, setIsSuggesting] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);
  const [portion, setPortion] = useState(1);
  const [newMeal, setNewMeal] = useState({
    mealType: 'breakfast' as const,
    name: '',
    calories: 0,
    protein: 0,
    carbs: 0,
    fat: 0,
    ingredients: '',
  });

  useEffect(() => {
    const stored = localStorage.getItem('nutritrack_meal_plans');
    if (stored) {
      setMealPlans(JSON.parse(stored));
    } else {
      // Load sample meal plans
      const samplePlans: MealPlan[] = [
        {
          id: '1',
          day: 'Monday',
          mealType: 'breakfast',
          name: 'Oatmeal with Berries',
          calories: 350,
          protein: 12,
          carbs: 58,
          fat: 8,
          ingredients: ['oats', 'blueberries', 'honey', 'almond milk'],
        },
        {
          id: '2',
          day: 'Monday',
          mealType: 'lunch',
          name: 'Grilled Chicken Salad',
          calories: 450,
          protein: 35,
          carbs: 25,
          fat: 22,
          ingredients: ['chicken breast', 'mixed greens', 'cherry tomatoes', 'olive oil', 'balsamic vinegar'],
        },
      ];
      setMealPlans(samplePlans);
      localStorage.setItem('nutritrack_meal_plans', JSON.stringify(samplePlans));
    }
  }, []);

  const saveMealPlans = (plans: MealPlan[]) => {
    localStorage.setItem('nutritrack_meal_plans', JSON.stringify(plans));
    setMealPlans(plans);
  };

  const addMeal = () => {
    if (!newMeal.name) return;

    const meal: MealPlan = {
      id: Date.now().toString(),
      day: selectedDay,
      ...newMeal,
      ingredients: newMeal.ingredients.split(',').map(i => i.trim()).filter(Boolean),
    };

    saveMealPlans([...mealPlans, meal]);
    setShowAddMeal(false);
    setPortion(1);
    setNewMeal({
      mealType: 'breakfast',
      name: '',
      calories: 0,
      protein: 0,
      carbs: 0,
      fat: 0,
      ingredients: '',
    });
  };

  const fetchAiSuggestions = async () => {
    setIsSuggesting(true);
    setAiError(null);
    try {
      const profile = getProfile();
      const response = await fetch(`${import.meta.env.VITE_API_URL || "http://localhost:4000"}/ai/meal-suggestions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          targetCalories: profile?.dailyCalories,
          targetProtein: profile?.targetProtein,
          targetCarbs: profile?.targetCarbs,
          targetFat: profile?.targetFat,
        }),
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();
      const suggestions = (data.suggestions || []).map((meal: MealPlan) => ({
        ...meal,
        id: `${Date.now()}-${meal.mealType}`,
        day: selectedDay,
      }));
      setAiSuggestions(suggestions);
    } catch (error) {
      console.error(error);
      setAiError("AI suggestions are unavailable. Check the backend connection.");
      setAiSuggestions([]);
    } finally {
      setIsSuggesting(false);
    }
  };

  const applySuggestions = () => {
    if (!aiSuggestions.length) return;
    saveMealPlans([...mealPlans, ...aiSuggestions]);
    setAiSuggestions([]);
  };

  const updateMealFromPortion = (mealName: string, nextPortion: number) => {
    const baseMeal = getMealByName(mealName);
    if (!baseMeal) return;

    setNewMeal((prev) => ({
      ...prev,
      name: baseMeal.name,
      calories: Math.round(baseMeal.calories * nextPortion),
      protein: Math.round(baseMeal.protein * nextPortion),
      carbs: Math.round(baseMeal.carbs * nextPortion),
      fat: Math.round(baseMeal.fat * nextPortion),
      ingredients: prev.ingredients || "",
    }));
  };

  const deleteMeal = (id: string) => {
    saveMealPlans(mealPlans.filter(m => m.id !== id));
  };

  const dayMeals = mealPlans.filter(m => m.day === selectedDay);
  const dayTotals = dayMeals.reduce(
    (acc, meal) => ({
      calories: acc.calories + meal.calories,
      protein: acc.protein + meal.protein,
      carbs: acc.carbs + meal.carbs,
      fat: acc.fat + meal.fat,
    }),
    { calories: 0, protein: 0, carbs: 0, fat: 0 }
  );

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-6xl mx-auto space-y-6">
        <motion.div variants={item} className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <span className="w-11 h-11 rounded-2xl bg-nutrition-soft text-nutrition flex items-center justify-center">
              <CalendarDays className="w-5 h-5" />
            </span>
            <div>
              <h1 className="text-2xl font-display font-semibold text-foreground">Meal Planner</h1>
              <p className="text-muted-foreground mt-0.5">Plan your weekly meals</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={fetchAiSuggestions}
              className="px-4 py-2.5 bg-gradient-to-r from-navy to-[#1f3a5f] text-white rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 flex items-center gap-2 shadow-[0_10px_24px_-10px_rgba(26,46,74,0.55)] disabled:opacity-60"
              disabled={isSuggesting}
            >
              <Sparkles className="w-4 h-4 text-[#3fcdbd]" />
              {isSuggesting ? "Thinking…" : "AI Suggest"}
            </button>
            <button
              onClick={() => setShowAddMeal(true)}
              className="px-4 py-2.5 bg-nutrition text-nutrition-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 flex items-center gap-2 shadow-[0_10px_24px_-10px_rgba(0,137,123,0.55)]"
            >
              <Plus className="w-4 h-4" />
              Add Meal
            </button>
          </div>
        </motion.div>

        {aiError && (
          <motion.div variants={item} className="bg-strength-soft/60 p-4 rounded-xl border border-strength/20 text-sm text-strength">
            {aiError}
          </motion.div>
        )}

        {aiSuggestions.length > 0 && (
          <motion.div variants={item} className="surface-card p-6 border-primary/15 bg-gradient-to-br from-secondary/60 to-transparent">
            <div className="flex items-center justify-between flex-wrap gap-3">
              <div className="flex items-center gap-3">
                <span className="w-9 h-9 rounded-xl bg-navy/10 text-navy dark:text-[#7fb8ff] flex items-center justify-center">
                  <Wand2 className="w-4 h-4" />
                </span>
                <div>
                  <h2 className="font-display font-medium text-foreground">AI Suggestions</h2>
                  <p className="text-sm text-muted-foreground mt-0.5">Review and apply suggested meals for {selectedDay}</p>
                </div>
              </div>
              <button
                onClick={applySuggestions}
                className="px-4 py-2 bg-primary text-primary-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150"
              >
                Apply all
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4">
              {aiSuggestions.map((meal) => (
                <div key={meal.id} className="bg-card p-4 rounded-xl border border-border/60">
                  <div className="text-xs uppercase tracking-wide text-nutrition font-medium mb-2">{meal.mealType}</div>
                  <div className="font-medium text-foreground">{meal.name}</div>
                  <div className="text-sm text-muted-foreground mt-2">
                    {meal.calories} cal · {meal.protein}g P · {meal.carbs}g C · {meal.fat}g F
                  </div>
                  <div className="flex gap-1.5 flex-wrap mt-3">
                    {meal.ingredients.map((ingredient, idx) => (
                      <span key={idx} className="px-2 py-1 bg-secondary text-xs text-foreground/70 rounded-lg">
                        {ingredient}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}

        {/* Day Selector */}
        <motion.div variants={item} className="surface-card p-2 flex gap-1.5 overflow-x-auto">
          {DAYS.map(day => (
            <button
              key={day}
              onClick={() => setSelectedDay(day)}
              className={`relative px-4 py-2 rounded-xl whitespace-nowrap transition-colors duration-150 ${
                selectedDay === day
                  ? 'text-nutrition-foreground'
                  : 'text-foreground/65 hover:bg-secondary'
              }`}
            >
              {selectedDay === day && (
                <motion.span
                  layoutId="day-pill"
                  className="absolute inset-0 bg-nutrition rounded-xl shadow-[0_8px_18px_-8px_rgba(0,137,123,0.55)]"
                  transition={{ type: "spring", stiffness: 500, damping: 35 }}
                />
              )}
              <span className="relative">{day}</span>
            </button>
          ))}
        </motion.div>

        {/* Day Summary */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">{selectedDay} Summary</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {[
              { label: "Calories", value: dayTotals.calories, suffix: "", accent: "text-foreground" },
              { label: "Protein", value: dayTotals.protein, suffix: "g", accent: "text-primary" },
              { label: "Carbs", value: dayTotals.carbs, suffix: "g", accent: "text-nutrition" },
              { label: "Fat", value: dayTotals.fat, suffix: "g", accent: "text-strength" },
            ].map((stat) => (
              <div key={stat.label}>
                <div className={`text-2xl font-display font-semibold ${stat.accent}`}>{stat.value}{stat.suffix}</div>
                <div className="text-sm text-muted-foreground">{stat.label}</div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Meals by Type */}
        <motion.div variants={item} className="space-y-4">
          {MEAL_TYPES.map(mealType => {
            const typeMeals = dayMeals.filter(m => m.mealType === mealType);
            return (
              <div key={mealType} className="surface-card overflow-hidden">
                <div className="p-4 border-b border-border flex items-center justify-between">
                  <h3 className="font-display font-medium text-foreground capitalize">{mealType}</h3>
                  <span className="text-xs text-muted-foreground px-2 py-0.5 rounded-full bg-secondary">
                    {typeMeals.length} {typeMeals.length === 1 ? "meal" : "meals"}
                  </span>
                </div>
                {typeMeals.length === 0 ? (
                  <div className="p-8 text-center text-muted-foreground text-sm">
                    No {mealType} planned for {selectedDay} yet
                  </div>
                ) : (
                  <div className="divide-y divide-border">
                    {typeMeals.map(meal => (
                      <div key={meal.id} className="p-4 hover:bg-secondary/50 transition-colors flex items-start justify-between group">
                        <div className="flex-1">
                          <h4 className="font-medium text-foreground mb-2">{meal.name}</h4>
                          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-muted-foreground mb-2">
                            <span>{meal.calories} cal</span>
                            <span><span className="text-primary font-medium">{meal.protein}g</span> protein</span>
                            <span><span className="text-nutrition font-medium">{meal.carbs}g</span> carbs</span>
                            <span><span className="text-strength font-medium">{meal.fat}g</span> fat</span>
                          </div>
                          {meal.ingredients.length > 0 && (
                            <div className="flex gap-1.5 flex-wrap">
                              {meal.ingredients.map((ingredient, idx) => (
                                <span
                                  key={idx}
                                  className="px-2 py-1 bg-secondary text-xs text-foreground/70 rounded-lg"
                                >
                                  {ingredient}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                        <button
                          onClick={() => deleteMeal(meal.id)}
                          className="p-2 text-muted-foreground/60 hover:text-destructive hover:bg-destructive/10 rounded-xl transition-colors opacity-0 group-hover:opacity-100"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </motion.div>

        {/* Add Meal Modal */}
        <AnimatePresence>
        {showAddMeal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.15 }}
            className="fixed inset-0 bg-navy-deep/40 backdrop-blur-[2px] flex items-center justify-center p-4 z-50"
          >
            <motion.div
              initial={{ opacity: 0, y: 16, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 10, scale: 0.98 }}
              transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
              className="bg-card rounded-2xl border border-border/60 shadow-2xl max-w-lg w-full p-6 max-h-[90vh] overflow-y-auto"
            >
              <div className="flex items-center gap-3 mb-4">
                <span className="w-10 h-10 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                  <Plus className="w-5 h-5" />
                </span>
                <h2 className="text-xl font-display font-semibold text-foreground">Add Meal to {selectedDay}</h2>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm text-foreground/75 mb-2">Meal Type</label>
                  <select
                    value={newMeal.mealType}
                    onChange={(e) => setNewMeal({ ...newMeal, mealType: e.target.value as any })}
                    className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  >
                    {MEAL_TYPES.map(type => (
                      <option key={type} value={type} className="capitalize">
                        {type}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm text-foreground/75 mb-2">Meal Name</label>
                  <input
                    type="text"
                    value={newMeal.name}
                    onChange={(e) => {
                      const name = e.target.value;
                      setNewMeal({ ...newMeal, name });
                      updateMealFromPortion(name, portion);
                    }}
                    placeholder="e.g., Grilled Salmon with Vegetables"
                    className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  />
                </div>

                <div>
                  <label className="block text-sm text-foreground/75 mb-2">Portion Size</label>
                  <input
                    type="number"
                    min={0.25}
                    step={0.25}
                    value={portion}
                    onChange={(e) => {
                      const nextPortion = Number(e.target.value) || 1;
                      setPortion(nextPortion);
                      updateMealFromPortion(newMeal.name, nextPortion);
                    }}
                    className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    If the meal name matches a known meal, macros update automatically.
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm text-foreground/75 mb-2">Calories</label>
                    <input
                      type="number"
                      value={newMeal.calories || ''}
                      onChange={(e) => setNewMeal({ ...newMeal, calories: parseFloat(e.target.value) || 0 })}
                      className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    />
                  </div>

                  <div>
                    <label className="block text-sm text-foreground/75 mb-2">Protein (g)</label>
                    <input
                      type="number"
                      value={newMeal.protein || ''}
                      onChange={(e) => setNewMeal({ ...newMeal, protein: parseFloat(e.target.value) || 0 })}
                      className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    />
                  </div>

                  <div>
                    <label className="block text-sm text-foreground/75 mb-2">Carbs (g)</label>
                    <input
                      type="number"
                      value={newMeal.carbs || ''}
                      onChange={(e) => setNewMeal({ ...newMeal, carbs: parseFloat(e.target.value) || 0 })}
                      className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    />
                  </div>

                  <div>
                    <label className="block text-sm text-foreground/75 mb-2">Fat (g)</label>
                    <input
                      type="number"
                      value={newMeal.fat || ''}
                      onChange={(e) => setNewMeal({ ...newMeal, fat: parseFloat(e.target.value) || 0 })}
                      className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm text-foreground/75 mb-2">
                    Ingredients <span className="text-muted-foreground">(comma-separated)</span>
                  </label>
                  <textarea
                    value={newMeal.ingredients}
                    onChange={(e) => setNewMeal({ ...newMeal, ingredients: e.target.value })}
                    placeholder="salmon, broccoli, olive oil, lemon"
                    rows={3}
                    className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 mt-6">
                <button
                  onClick={() => setShowAddMeal(false)}
                  className="px-4 py-2 text-foreground/75 hover:bg-secondary rounded-xl transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={addMeal}
                  className="px-4 py-2 bg-nutrition text-nutrition-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 shadow-[0_10px_24px_-10px_rgba(0,137,123,0.55)]"
                >
                  Add Meal
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
}
