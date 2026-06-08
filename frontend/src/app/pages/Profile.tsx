import { useState, useEffect } from "react";
import { useNavigate } from "react-router";
import { Save, User, Target, Salad, Sparkles } from "lucide-react";
import { motion } from "motion/react";
import { getProfile, saveProfile, calculateDailyTarget, type UserProfile } from "../utils/storage";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

export function Profile() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState<Partial<UserProfile>>({
    name: '',
    age: 25,
    weight: 70,
    height: 170,
    gender: 'male',
    goal: 'maintenance',
    activityLevel: 'moderate',
    dietaryPreferences: [],
    allergies: [],
  });

  useEffect(() => {
    const existing = getProfile();
    if (existing) {
      setFormData(existing);
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const targets = calculateDailyTarget(formData);
    const profile: UserProfile = {
      ...formData,
      ...targets,
    } as UserProfile;
    saveProfile(profile);
    navigate('/');
  };

  const handleArrayInput = (field: 'dietaryPreferences' | 'allergies', value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: value.split(',').map(item => item.trim()).filter(Boolean),
    }));
  };

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-3xl mx-auto">
        <motion.div variants={item} className="mb-8 flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-navy to-teal flex items-center justify-center text-white text-xl font-display font-semibold shadow-[0_12px_28px_-10px_rgba(26,46,74,0.5)]">
            {(formData.name?.[0] || "G").toUpperCase()}
          </div>
          <div>
            <h1 className="text-2xl font-display font-semibold text-foreground">Profile Settings</h1>
            <p className="text-muted-foreground mt-0.5">Set up your profile to get personalized nutrition &amp; training plans</p>
          </div>
        </motion.div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Personal Information */}
          <motion.div variants={item} className="surface-card p-6">
            <div className="flex items-center gap-3 mb-6">
              <span className="w-10 h-10 rounded-xl bg-secondary text-primary flex items-center justify-center">
                <User className="w-5 h-5" />
              </span>
              <h2 className="font-display font-medium text-foreground">Personal Information</h2>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="col-span-2">
                <label className="block text-sm text-foreground/75 mb-2">Name</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                />
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">Age</label>
                <input
                  type="number"
                  value={formData.age}
                  onChange={(e) => setFormData({ ...formData, age: parseInt(e.target.value) })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                />
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">Gender</label>
                <select
                  value={formData.gender}
                  onChange={(e) => setFormData({ ...formData, gender: e.target.value as any })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                >
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">Weight (kg)</label>
                <input
                  type="number"
                  value={formData.weight}
                  onChange={(e) => setFormData({ ...formData, weight: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  step="0.1"
                  required
                />
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">Height (cm)</label>
                <input
                  type="number"
                  value={formData.height}
                  onChange={(e) => setFormData({ ...formData, height: parseFloat(e.target.value) })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                />
              </div>
            </div>
          </motion.div>

          {/* Goals & Activity */}
          <motion.div variants={item} className="surface-card p-6">
            <div className="flex items-center gap-3 mb-6">
              <span className="w-10 h-10 rounded-xl bg-strength-soft text-strength flex items-center justify-center">
                <Target className="w-5 h-5" />
              </span>
              <h2 className="font-display font-medium text-foreground">Goals &amp; Activity</h2>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-foreground/75 mb-2">Fitness Goal</label>
                <select
                  value={formData.goal}
                  onChange={(e) => setFormData({ ...formData, goal: e.target.value as any })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                >
                  <option value="weight_loss">Weight Loss</option>
                  <option value="weight_gain">Weight Gain</option>
                  <option value="muscle_gain">Muscle Gain</option>
                  <option value="maintenance">Maintenance</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">Activity Level</label>
                <select
                  value={formData.activityLevel}
                  onChange={(e) => setFormData({ ...formData, activityLevel: e.target.value as any })}
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  required
                >
                  <option value="sedentary">Sedentary (little to no exercise)</option>
                  <option value="light">Light (exercise 1-3 days/week)</option>
                  <option value="moderate">Moderate (exercise 3-5 days/week)</option>
                  <option value="active">Active (exercise 6-7 days/week)</option>
                  <option value="very_active">Very Active (intense exercise daily)</option>
                </select>
              </div>
            </div>
          </motion.div>

          {/* Dietary Preferences */}
          <motion.div variants={item} className="surface-card p-6">
            <div className="flex items-center gap-3 mb-6">
              <span className="w-10 h-10 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                <Salad className="w-5 h-5" />
              </span>
              <h2 className="font-display font-medium text-foreground">Dietary Preferences</h2>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-foreground/75 mb-2">
                  Dietary Preferences <span className="text-muted-foreground">(comma-separated)</span>
                </label>
                <input
                  type="text"
                  value={formData.dietaryPreferences?.join(', ')}
                  onChange={(e) => handleArrayInput('dietaryPreferences', e.target.value)}
                  placeholder="e.g., vegetarian, low-carb, gluten-free"
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                />
              </div>

              <div>
                <label className="block text-sm text-foreground/75 mb-2">
                  Allergies <span className="text-muted-foreground">(comma-separated)</span>
                </label>
                <input
                  type="text"
                  value={formData.allergies?.join(', ')}
                  onChange={(e) => handleArrayInput('allergies', e.target.value)}
                  placeholder="e.g., peanuts, dairy, shellfish"
                  className="w-full px-4 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                />
              </div>
            </div>
          </motion.div>

          {/* Calculated Targets Preview */}
          {formData.weight && formData.height && formData.age && (
            <motion.div variants={item} className="surface-card p-6 bg-gradient-to-br from-navy to-navy-deep text-white border-transparent overflow-hidden relative">
              <div className="absolute -right-8 -top-12 w-44 h-44 rounded-full bg-white/10 blur-2xl" />
              <div className="relative flex items-center gap-2.5 mb-4">
                <span className="w-9 h-9 rounded-xl bg-white/15 backdrop-blur-sm flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-[#3fcdbd]" />
                </span>
                <h3 className="font-display font-medium">Calculated Daily Targets</h3>
              </div>
              <div className="relative grid grid-cols-2 sm:grid-cols-4 gap-4">
                {(() => {
                  const targets = calculateDailyTarget(formData);
                  const rows = [
                    { label: "Calories", value: targets.calories, suffix: "" },
                    { label: "Protein", value: targets.protein, suffix: "g" },
                    { label: "Carbs", value: targets.carbs, suffix: "g" },
                    { label: "Fat", value: targets.fat, suffix: "g" },
                  ];
                  return rows.map((row) => (
                    <div key={row.label} className="bg-white/10 backdrop-blur-sm rounded-xl p-3.5">
                      <div className="text-2xl font-display font-semibold">{row.value}{row.suffix}</div>
                      <div className="text-sm text-white/70">{row.label}</div>
                    </div>
                  ));
                })()}
              </div>
            </motion.div>
          )}

          {/* Submit */}
          <motion.div variants={item} className="flex justify-end gap-3">
            <button
              type="button"
              onClick={() => navigate('/')}
              className="px-6 py-2.5 text-foreground/75 hover:bg-secondary rounded-xl transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-2.5 bg-primary text-primary-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 flex items-center gap-2 shadow-[0_10px_24px_-10px_rgba(26,46,74,0.55)]"
            >
              <Save className="w-4 h-4" />
              Save Profile
            </button>
          </motion.div>
        </form>
      </motion.div>
    </div>
  );
}
