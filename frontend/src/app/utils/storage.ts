// Local storage utilities - will be replaced with Supabase when connected

export interface UserProfile {
  name: string;
  age: number;
  weight: number;
  height: number;
  gender: 'male' | 'female' | 'other';
  goal: 'weight_loss' | 'weight_gain' | 'muscle_gain' | 'maintenance';
  activityLevel: 'sedentary' | 'light' | 'moderate' | 'active' | 'very_active';
  dietaryPreferences: string[];
  allergies: string[];
  dailyCalories: number;
  targetProtein: number;
  targetCarbs: number;
  targetFat: number;
}

export interface MacroEntry {
  date: string;
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
  meals: MealLog[];
}

export interface MealLog {
  id: string;
  name: string;
  time: string;
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
}

export interface WeightLog {
  date: string;
  weight: number;
}

export function getProfile(): UserProfile | null {
  const data = localStorage.getItem('nutritrack_profile');
  return data ? JSON.parse(data) : null;
}

export function saveProfile(profile: UserProfile): void {
  localStorage.setItem('nutritrack_profile', JSON.stringify(profile));
}

export function getTodayMacros(): MacroEntry | null {
  const today = new Date().toISOString().split('T')[0];
  const data = localStorage.getItem(`nutritrack_macros_${today}`);
  return data ? JSON.parse(data) : { date: today, calories: 0, protein: 0, carbs: 0, fat: 0, meals: [] };
}

export function saveMacroEntry(entry: MacroEntry): void {
  localStorage.setItem(`nutritrack_macros_${entry.date}`, JSON.stringify(entry));
}

export function getWeightLogs(): WeightLog[] {
  const data = localStorage.getItem('nutritrack_weight_logs');
  return data ? JSON.parse(data) : [];
}

export function saveWeightLog(entry: WeightLog): void {
  const logs = getWeightLogs();
  const filtered = logs.filter((log) => log.date !== entry.date);
  const updated = [...filtered, entry].sort((a, b) => a.date.localeCompare(b.date));
  localStorage.setItem('nutritrack_weight_logs', JSON.stringify(updated));
}

export function getWeeklyProgress(): any[] {
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const today = new Date();
  const profile = getProfile();
  const target = profile?.dailyCalories || 2000;

  return days.map((day, index) => {
    const date = new Date(today);
    date.setDate(today.getDate() - (6 - index));
    const dateStr = date.toISOString().split('T')[0];
    const data = localStorage.getItem(`nutritrack_macros_${dateStr}`);
    const macros = data ? JSON.parse(data) : null;

    return {
      day,
      calories: macros?.calories || 0,
      target,
    };
  });
}

export function calculateDailyTarget(profile: Partial<UserProfile>): {
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
} {
  if (!profile.weight || !profile.height || !profile.age || !profile.gender) {
    return { calories: 2000, protein: 150, carbs: 200, fat: 65 };
  }

  // Calculate BMR using Mifflin-St Jeor Equation
  let bmr: number;
  if (profile.gender === 'male') {
    bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age + 5;
  } else {
    bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age - 161;
  }

  // Activity multipliers
  const activityMultipliers = {
    sedentary: 1.2,
    light: 1.375,
    moderate: 1.55,
    active: 1.725,
    very_active: 1.9,
  };

  const tdee = bmr * (activityMultipliers[profile.activityLevel || 'moderate']);

  // Adjust based on goal
  let calories = tdee;
  if (profile.goal === 'weight_loss') {
    calories = tdee - 500; // 500 calorie deficit
  } else if (profile.goal === 'weight_gain') {
    calories = tdee + 500; // 500 calorie surplus
  } else if (profile.goal === 'muscle_gain') {
    calories = tdee + 300; // 300 calorie surplus
  }

  // Calculate macros (40% carbs, 30% protein, 30% fat for balanced diet)
  const protein = Math.round((calories * 0.3) / 4); // 4 calories per gram
  const carbs = Math.round((calories * 0.4) / 4);
  const fat = Math.round((calories * 0.3) / 9); // 9 calories per gram

  return {
    calories: Math.round(calories),
    protein,
    carbs,
    fat,
  };
}
