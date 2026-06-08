import { useState, useEffect } from "react";
import { ShoppingCart, Check, RefreshCw, Carrot, Beef, Milk, Wheat, Package } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const fadeUp = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

const CATEGORY_ICONS: Record<string, typeof Carrot> = {
  Produce: Carrot,
  Protein: Beef,
  Dairy: Milk,
  Grains: Wheat,
  Other: Package,
};

interface GroceryItem {
  id: string;
  name: string;
  quantity: number;
  unit: string;
  category: string;
  checked: boolean;
}

const CATEGORIES = ['Produce', 'Protein', 'Dairy', 'Grains', 'Other'];

export function GroceryList() {
  const [groceryItems, setGroceryItems] = useState<GroceryItem[]>([]);

  useEffect(() => {
    loadGroceryList();
  }, []);

  const loadGroceryList = () => {
    // Auto-generate from meal plans
    const mealPlans = localStorage.getItem('nutritrack_meal_plans');
    if (mealPlans) {
      const plans = JSON.parse(mealPlans);
      const ingredientMap = new Map<string, { quantity: number; unit: string; category: string }>();

      plans.forEach((plan: any) => {
        plan.ingredients?.forEach((ingredient: string) => {
          const normalized = ingredient.toLowerCase().trim();
          if (ingredientMap.has(normalized)) {
            const existing = ingredientMap.get(normalized)!;
            ingredientMap.set(normalized, {
              ...existing,
              quantity: existing.quantity + 1,
            });
          } else {
            ingredientMap.set(normalized, {
              quantity: 1,
              unit: 'serving',
              category: categorizeIngredient(normalized),
            });
          }
        });
      });

      const items: GroceryItem[] = Array.from(ingredientMap.entries()).map(([name, data], idx) => ({
        id: idx.toString(),
        name,
        ...data,
        checked: false,
      }));

      setGroceryItems(items);
    }
  };

  const categorizeIngredient = (ingredient: string): string => {
    const produceKeywords = ['lettuce', 'tomato', 'broccoli', 'spinach', 'carrot', 'berry', 'apple', 'banana', 'lemon', 'greens'];
    const proteinKeywords = ['chicken', 'salmon', 'beef', 'turkey', 'egg', 'tofu', 'fish'];
    const dairyKeywords = ['milk', 'cheese', 'yogurt', 'butter', 'cream'];
    const grainKeywords = ['bread', 'rice', 'pasta', 'oats', 'quinoa'];

    if (produceKeywords.some(k => ingredient.includes(k))) return 'Produce';
    if (proteinKeywords.some(k => ingredient.includes(k))) return 'Protein';
    if (dairyKeywords.some(k => ingredient.includes(k))) return 'Dairy';
    if (grainKeywords.some(k => ingredient.includes(k))) return 'Grains';
    return 'Other';
  };

  const toggleItem = (id: string) => {
    setGroceryItems(items =>
      items.map(item =>
        item.id === id ? { ...item, checked: !item.checked } : item
      )
    );
  };

  const checkedCount = groceryItems.filter(item => item.checked).length;
  const totalCount = groceryItems.length;

  const progressPercent = totalCount > 0 ? (checkedCount / totalCount) * 100 : 0;

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-4xl mx-auto space-y-6">
        <motion.div variants={fadeUp} className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <span className="w-11 h-11 rounded-2xl bg-nutrition-soft text-nutrition flex items-center justify-center">
              <ShoppingCart className="w-5 h-5" />
            </span>
            <div>
              <h1 className="text-2xl font-display font-semibold text-foreground">Grocery List</h1>
              <p className="text-muted-foreground mt-0.5">Auto-generated from your meal plans</p>
            </div>
          </div>
          <button
            onClick={loadGroceryList}
            className="px-4 py-2.5 bg-nutrition text-nutrition-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 flex items-center gap-2 shadow-[0_10px_24px_-10px_rgba(0,137,123,0.55)]"
          >
            <RefreshCw className="w-4 h-4" />
            Refresh List
          </button>
        </motion.div>

        {/* Progress */}
        <motion.div variants={fadeUp} className="surface-card p-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-display font-medium text-foreground">Shopping Progress</h2>
            <span className="text-sm text-muted-foreground px-2.5 py-1 rounded-full bg-secondary">
              {checkedCount} of {totalCount} items
            </span>
          </div>
          <div className="h-2.5 bg-secondary rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-nutrition rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${progressPercent}%` }}
              transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: 0.15 }}
            />
          </div>
          {totalCount > 0 && progressPercent === 100 && (
            <p className="text-sm text-nutrition mt-3 flex items-center gap-1.5">
              <Check className="w-4 h-4" /> All items checked off — you're ready to cook!
            </p>
          )}
        </motion.div>

        {/* Grocery Items by Category */}
        {groceryItems.length === 0 ? (
          <motion.div variants={fadeUp} className="surface-card p-12 text-center">
            <span className="w-16 h-16 rounded-2xl bg-nutrition-soft text-nutrition flex items-center justify-center mx-auto mb-4">
              <ShoppingCart className="w-7 h-7" />
            </span>
            <p className="text-foreground font-medium">No grocery items yet</p>
            <p className="text-sm text-muted-foreground mt-1">
              Add meals to your meal planner and they'll automatically populate here
            </p>
          </motion.div>
        ) : (
          <motion.div variants={fadeUp} className="space-y-4">
            {CATEGORIES.map(category => {
              const categoryItems = groceryItems.filter(gi => gi.category === category);
              if (categoryItems.length === 0) return null;
              const CategoryIcon = CATEGORY_ICONS[category] || Package;
              const categoryDone = categoryItems.filter(gi => gi.checked).length;

              return (
                <div key={category} className="surface-card overflow-hidden">
                  <div className="p-4 border-b border-border flex items-center justify-between">
                    <div className="flex items-center gap-2.5">
                      <span className="w-8 h-8 rounded-lg bg-nutrition-soft text-nutrition flex items-center justify-center">
                        <CategoryIcon className="w-4 h-4" />
                      </span>
                      <h3 className="font-display font-medium text-foreground">{category}</h3>
                    </div>
                    <span className="text-xs text-muted-foreground px-2 py-0.5 rounded-full bg-secondary">
                      {categoryDone}/{categoryItems.length}
                    </span>
                  </div>
                  <div className="divide-y divide-border">
                    {categoryItems.map(gi => (
                      <button
                        key={gi.id}
                        onClick={() => toggleItem(gi.id)}
                        className="w-full p-4 flex items-center gap-4 hover:bg-secondary/50 transition-colors text-left group"
                      >
                        <span
                          className={`w-5 h-5 rounded-md border-2 flex items-center justify-center transition-all duration-150 ${
                            gi.checked
                              ? 'bg-nutrition border-nutrition'
                              : 'border-border group-hover:border-nutrition/50'
                          }`}
                        >
                          <AnimatePresence>
                            {gi.checked && (
                              <motion.span
                                initial={{ scale: 0, opacity: 0 }}
                                animate={{ scale: 1, opacity: 1 }}
                                exit={{ scale: 0, opacity: 0 }}
                                transition={{ duration: 0.15 }}
                              >
                                <Check className="w-3 h-3 text-nutrition-foreground" />
                              </motion.span>
                            )}
                          </AnimatePresence>
                        </span>
                        <div className="flex-1">
                          <div className={`font-medium transition-colors ${gi.checked ? 'line-through text-muted-foreground/60' : 'text-foreground'}`}>
                            {gi.name}
                          </div>
                          <div className="text-sm text-muted-foreground">
                            {gi.quantity} {gi.unit}
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              );
            })}
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
