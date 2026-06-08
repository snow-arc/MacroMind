import { useState, useEffect } from "react";
import { Plus, Trash2, Apple, Search, Flame, Target, Gauge, UtensilsCrossed } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import { getTodayMacros, saveMacroEntry, getProfile, type MealLog } from "../utils/storage";
import { searchMeals, type MealOption } from "../utils/mealDatabase";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

export function MacroTracker() {
  const [todayData, setTodayData] = useState<any>(null);
  const [profile, setProfile] = useState<any>(null);
  const [showAddMeal, setShowAddMeal] = useState(false);
  const [mealSearch, setMealSearch] = useState('');
  const [searchResults, setSearchResults] = useState<MealOption[]>([]);
  const [showResults, setShowResults] = useState(false);
  const [selectedMealBase, setSelectedMealBase] = useState<MealOption | null>(null);
  const [portion, setPortion] = useState(1);
  const [newMeal, setNewMeal] = useState({
    name: '',
    time: new Date().toTimeString().slice(0, 5),
    calories: 0,
    protein: 0,
    carbs: 0,
    fat: 0,
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = () => {
    setTodayData(getTodayMacros());
    setProfile(getProfile());
  };

  const handleMealSearch = (query: string) => {
    setMealSearch(query);
    setNewMeal({ ...newMeal, name: query });
    setSearchResults(searchMeals(query));
    setShowResults(true);
  };

  const selectMeal = (meal: MealOption) => {
    setSelectedMealBase(meal);
    setPortion(1);
    calculateMacros(meal, 1);
    setMealSearch(meal.name);
    setShowResults(false);
  };

  const calculateMacros = (baseMeal: MealOption, portionSize: number) => {
    setNewMeal({
      name: baseMeal.name,
      time: newMeal.time,
      calories: Math.round(baseMeal.calories * portionSize),
      protein: Math.round(baseMeal.protein * portionSize),
      carbs: Math.round(baseMeal.carbs * portionSize),
      fat: Math.round(baseMeal.fat * portionSize),
    });
  };

  const handlePortionChange = (newPortion: number) => {
    setPortion(newPortion);
    if (selectedMealBase) {
      calculateMacros(selectedMealBase, newPortion);
    }
  };

  const addMeal = () => {
    if (!newMeal.name || newMeal.calories === 0) return;

    const meal: MealLog = {
      id: Date.now().toString(),
      ...newMeal,
    };

    const updated = {
      ...todayData,
      meals: [...(todayData?.meals || []), meal],
      calories: (todayData?.calories || 0) + newMeal.calories,
      protein: (todayData?.protein || 0) + newMeal.protein,
      carbs: (todayData?.carbs || 0) + newMeal.carbs,
      fat: (todayData?.fat || 0) + newMeal.fat,
    };

    saveMacroEntry(updated);
    setTodayData(updated);
    setShowAddMeal(false);
    setMealSearch('');
    setSearchResults([]);
    setShowResults(false);
    setSelectedMealBase(null);
    setPortion(1);
    setNewMeal({
      name: '',
      time: new Date().toTimeString().slice(0, 5),
      calories: 0,
      protein: 0,
      carbs: 0,
      fat: 0,
    });
  };

  const deleteMeal = (mealId: string) => {
    const meal = todayData.meals.find((m: MealLog) => m.id === mealId);
    if (!meal) return;

    const updated = {
      ...todayData,
      meals: todayData.meals.filter((m: MealLog) => m.id !== mealId),
      calories: todayData.calories - meal.calories,
      protein: todayData.protein - meal.protein,
      carbs: todayData.carbs - meal.carbs,
      fat: todayData.fat - meal.fat,
    };

    saveMacroEntry(updated);
    setTodayData(updated);
  };

  const dailyTarget = profile?.dailyCalories || 2000;
  const consumed = todayData?.calories || 0;
  const remaining = Math.max(0, dailyTarget - consumed);

  const summaryCards = [
    { label: "Consumed", value: consumed, icon: Flame, accent: "text-nutrition", chip: "bg-nutrition-soft" },
    { label: "Target", value: dailyTarget, icon: Target, accent: "text-primary", chip: "bg-secondary" },
    { label: "Remaining", value: remaining, icon: Gauge, accent: "text-strength", chip: "bg-strength-soft" },
  ];

  return (
    <div className="p-8">
      <motion.div
        initial="hidden"
        animate="show"
        variants={container}
        className="max-w-5xl mx-auto space-y-6"
      >
        <motion.div variants={item} className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <span className="w-11 h-11 rounded-2xl bg-nutrition-soft text-nutrition flex items-center justify-center">
              <Apple className="w-5 h-5" />
            </span>
            <div>
              <h1 className="text-2xl font-display font-semibold text-foreground">Macro Tracker</h1>
              <p className="text-muted-foreground mt-0.5">
                {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}
              </p>
            </div>
          </div>
          <button
            onClick={() => setShowAddMeal(true)}
            className="px-4 py-2.5 bg-nutrition text-nutrition-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 flex items-center gap-2 shadow-[0_10px_24px_-10px_rgba(0,137,123,0.55)]"
          >
            <Plus className="w-4 h-4" />
            Log Meal
          </button>
        </motion.div>

        {/* Daily Summary */}
        <motion.div variants={item} className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {summaryCards.map(({ label, value, icon: Icon, accent, chip }) => (
            <div key={label} className="surface-card surface-card-hover p-6">
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm text-muted-foreground">{label}</span>
                <span className={`w-9 h-9 rounded-xl ${chip} ${accent} flex items-center justify-center`}>
                  <Icon className="w-4 h-4" />
                </span>
              </div>
              <div className={`text-3xl font-display font-semibold ${accent}`}>{value}</div>
              <div className="text-sm text-muted-foreground mt-0.5">calories</div>
            </div>
          ))}
        </motion.div>

        {/* Macros Progress */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">Macros</h2>
          <div className="space-y-4">
            {[
              { label: "Protein", value: todayData?.protein || 0, target: profile?.targetProtein || 150, barClass: "bg-primary" },
              { label: "Carbs", value: todayData?.carbs || 0, target: profile?.targetCarbs || 200, barClass: "bg-nutrition" },
              { label: "Fat", value: todayData?.fat || 0, target: profile?.targetFat || 65, barClass: "bg-strength" },
            ].map((macro) => (
              <div key={macro.label}>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-foreground/75">{macro.label}</span>
                  <span className="text-sm font-medium text-foreground">
                    {macro.value}g / {macro.target}g
                  </span>
                </div>
                <div className="h-3 bg-secondary rounded-full overflow-hidden">
                  <motion.div
                    className={`h-full ${macro.barClass} rounded-full`}
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(100, (macro.value / macro.target) * 100)}%` }}
                    transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: 0.15 }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Meals List */}
        <motion.div variants={item} className="surface-card overflow-hidden">
          <div className="p-6 border-b border-border">
            <h2 className="font-display font-medium text-foreground">Today's Meals</h2>
          </div>

          {!todayData?.meals || todayData.meals.length === 0 ? (
            <div className="p-12 text-center">
              <span className="w-16 h-16 rounded-2xl bg-nutrition-soft text-nutrition flex items-center justify-center mx-auto mb-4">
                <UtensilsCrossed className="w-7 h-7" />
              </span>
              <p className="text-foreground font-medium">No meals logged yet</p>
              <p className="text-sm text-muted-foreground mt-1">Click "Log Meal" to add your first entry of the day</p>
            </div>
          ) : (
            <div className="divide-y divide-border">
              {todayData.meals.map((meal: MealLog) => (
                <div key={meal.id} className="p-6 flex items-center justify-between hover:bg-secondary/50 transition-colors group">
                  <div className="flex items-center gap-4 flex-1">
                    <span className="w-10 h-10 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center shrink-0">
                      <Apple className="w-4 h-4" />
                    </span>
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-1.5">
                        <h3 className="font-medium text-foreground">{meal.name}</h3>
                        <span className="text-xs text-muted-foreground px-2 py-0.5 rounded-full bg-secondary">{meal.time}</span>
                      </div>
                      <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm">
                        <span className="text-muted-foreground">
                          <span className="font-medium text-foreground">{meal.calories}</span> cal
                        </span>
                        <span className="text-muted-foreground">
                          <span className="font-medium text-primary">{meal.protein}g</span> protein
                        </span>
                        <span className="text-muted-foreground">
                          <span className="font-medium text-nutrition">{meal.carbs}g</span> carbs
                        </span>
                        <span className="text-muted-foreground">
                          <span className="font-medium text-strength">{meal.fat}g</span> fat
                        </span>
                      </div>
                    </div>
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
              className="bg-card rounded-2xl border border-border/60 shadow-2xl max-w-md w-full p-6 max-h-[90vh] overflow-y-auto"
            >
              <div className="flex items-center gap-3 mb-4">
                <span className="w-10 h-10 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                  <UtensilsCrossed className="w-5 h-5" />
                </span>
                <h2 className="text-xl font-display font-semibold text-foreground">Log Meal</h2>
              </div>

              <div className="space-y-4">
                <div className="relative">
                  <label className="block text-sm text-foreground/75 mb-2">
                    Select Meal from Database
                  </label>
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground/70" />
                    <input
                      type="text"
                      value={mealSearch}
                      onChange={(e) => handleMealSearch(e.target.value)}
                      onFocus={() => {
                        setSearchResults(searchMeals(mealSearch));
                        setShowResults(true);
                      }}
                      placeholder="Search meals or browse all"
                      className="w-full pl-10 pr-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    />
                  </div>

                  {/* Search Results Dropdown */}
                  {showResults && searchResults.length > 0 && (
                    <div className="absolute z-10 w-full mt-1 bg-card border border-border rounded-lg shadow-lg max-h-60 overflow-y-auto">
                      {searchResults.map((meal, idx) => (
                        <button
                          key={idx}
                          onClick={() => selectMeal(meal)}
                          className="w-full px-4 py-3 text-left hover:bg-secondary/60 border-b border-border last:border-b-0"
                        >
                          <div className="flex items-center justify-between">
                            <div>
                              <div className="font-medium text-foreground">{meal.name}</div>
                              <div className="text-xs text-muted-foreground">{meal.category}</div>
                            </div>
                            <div className="text-sm text-muted-foreground">{meal.calories} cal</div>
                          </div>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <label className="block text-sm text-foreground/75 mb-2">Time</label>
                  <input
                    type="time"
                    value={newMeal.time}
                    onChange={(e) => setNewMeal({ ...newMeal, time: e.target.value })}
                    className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  />
                </div>

                {selectedMealBase && (
                  <div className="space-y-3">
                    <div className="bg-secondary/50 rounded-lg p-3 border border-border">
                      <div className="text-xs text-muted-foreground mb-1">Base serving (1.0):</div>
                      <div className="flex gap-3 text-xs">
                        <span className="text-foreground/75">
                          {selectedMealBase.calories} cal
                        </span>
                        <span className="text-foreground/75">
                          {selectedMealBase.protein}g protein
                        </span>
                        <span className="text-foreground/75">
                          {selectedMealBase.carbs}g carbs
                        </span>
                        <span className="text-foreground/75">
                          {selectedMealBase.fat}g fat
                        </span>
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm text-foreground/75 mb-2">
                        Portion Size (servings)
                      </label>
                      <input
                        type="number"
                        value={portion}
                        onChange={(e) => handlePortionChange(parseFloat(e.target.value) || 1)}
                        step="0.5"
                        min="0.1"
                        className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                        placeholder="1.0"
                      />
                      <p className="text-xs text-muted-foreground mt-1">
                        Enter 1 for standard serving, 0.5 for half, 2 for double, etc.
                      </p>
                    </div>
                  </div>
                )}

                {newMeal.calories > 0 && selectedMealBase && (
                  <div className="bg-nutrition-soft/60 border border-nutrition/20 rounded-xl p-4">
                    <h4 className="text-sm font-medium text-nutrition mb-3">
                      Calculated Macros ({portion} serving{portion !== 1 ? 's' : ''})
                    </h4>
                    <div className="grid grid-cols-2 gap-3">
                      <div className="bg-card rounded-xl p-3 border border-border/50">
                        <div className="text-xs text-muted-foreground">Calories</div>
                        <div className="text-lg font-display font-semibold text-foreground">{newMeal.calories}</div>
                      </div>
                      <div className="bg-card rounded-xl p-3 border border-border/50">
                        <div className="text-xs text-muted-foreground">Protein</div>
                        <div className="text-lg font-display font-semibold text-primary">{newMeal.protein}g</div>
                      </div>
                      <div className="bg-card rounded-xl p-3 border border-border/50">
                        <div className="text-xs text-muted-foreground">Carbs</div>
                        <div className="text-lg font-display font-semibold text-nutrition">{newMeal.carbs}g</div>
                      </div>
                      <div className="bg-card rounded-xl p-3 border border-border/50">
                        <div className="text-xs text-muted-foreground">Fat</div>
                        <div className="text-lg font-display font-semibold text-strength">{newMeal.fat}g</div>
                      </div>
                    </div>
                  </div>
                )}

                {!selectedMealBase && newMeal.name && (
                  <div className="bg-strength-soft/50 border border-strength/20 rounded-xl p-3">
                    <p className="text-sm text-strength">
                      Please select a meal from the dropdown to calculate macros automatically
                    </p>
                  </div>
                )}
              </div>

              <div className="flex justify-end gap-3 mt-6">
                <button
                  onClick={() => {
                    setShowAddMeal(false);
                    setMealSearch('');
                    setSelectedMealBase(null);
                    setPortion(1);
                    setShowResults(false);
                  }}
                  className="px-4 py-2 text-foreground/75 hover:bg-secondary rounded-xl transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={addMeal}
                  disabled={!selectedMealBase || !newMeal.calories}
                  className={`px-4 py-2 rounded-xl transition-all duration-150 ${
                    selectedMealBase && newMeal.calories
                      ? 'bg-nutrition text-nutrition-foreground hover:brightness-110 active:scale-[0.98] shadow-[0_10px_24px_-10px_rgba(0,137,123,0.55)]'
                      : 'bg-muted text-muted-foreground cursor-not-allowed'
                  }`}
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
