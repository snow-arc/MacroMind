// Fake API for demos. Enabled with VITE_MOCK=true in .env. Data resets on page reload.
import type { AxiosRequestConfig, AxiosResponse } from 'axios';
import { extraRoute } from './mockExtra';

const foods = [
  { id: 'f1', name: 'Hummus', brand: 'Homemade', calories: 166, protein: 8, carbs: 14, fat: 10 },
  { id: 'f2', name: 'Grilled chicken breast', calories: 165, protein: 31, carbs: 0, fat: 4 },
  { id: 'f3', name: 'Rice, cooked', calories: 206, protein: 4, carbs: 45, fat: 0 },
  { id: 'f4', name: 'Falafel (3 pieces)', calories: 171, protein: 7, carbs: 16, fat: 9 },
  { id: 'f5', name: 'Banana', calories: 105, protein: 1, carbs: 27, fat: 0 },
  { id: 'f6', name: 'Greek yogurt', brand: 'Plain', calories: 100, protein: 17, carbs: 6, fat: 0 },
];
type Meal = { type?: string; id: string; name: string; calories: number; protein: number; carbs: number; fat: number };
export const meals: Meal[] = [{ id: 'm0', name: 'Oats with banana', calories: 350, protein: 12, carbs: 60, fat: 7 }];
const history = [
  { date: 'Nov 21', oneRepMax: 70 }, { date: 'Nov 28', oneRepMax: 72.5 },
  { date: 'Dec 5', oneRepMax: 75 }, { date: 'Dec 12', oneRepMax: 76.7 },
];
let scanCount = 0;
const sum = (k: keyof Meal) => meals.reduce((t, m) => t + (m[k] as number), 0);

export async function mockAdapter(cfg: AxiosRequestConfig): Promise<AxiosResponse> {
  await new Promise((r) => setTimeout(r, 300));
  const url = cfg.url ?? '';
  const method = (cfg.method ?? 'get').toLowerCase();
  const body = typeof cfg.data === 'string' ? JSON.parse(cfg.data) : cfg.data;
  const ok = (data: unknown): AxiosResponse => ({ data, status: 200, statusText: 'OK', headers: {}, config: cfg as never });

  const extra = extraRoute(url, method, cfg.params, body);
  if (extra !== undefined) return ok(extra);

  if (url.endsWith('/auth/login')) return ok({ accessToken: 'mock-access', refreshToken: 'mock-refresh' });
  if (url.endsWith('/auth/refresh')) return ok({ accessToken: 'mock-access', refreshToken: 'mock-refresh' });
  if (url.endsWith('/dashboard/today'))
    return ok({ calories: sum('calories'), calorieTarget: 2200, protein: sum('protein'), carbs: sum('carbs'), fat: sum('fat'),
      netCarbs: Math.max(0, sum('carbs') - 8), meals });
  if (url.endsWith('/foods/search')) {
    const q = String(cfg.params?.q ?? '').toLowerCase();
    return ok(foods.filter((f) => f.name.toLowerCase().includes(q)));
  }
  if (url.endsWith('/meals') && method === 'post') {
    const f = foods.find((x) => x.id === body.foodId);
    meals.push(f ? { id: `m${meals.length}`, name: f.name, calories: f.calories, protein: f.protein, carbs: f.carbs, fat: f.fat }
      : { id: `m${meals.length}`, name: body.scannedLabel, calories: 420, protein: 20, carbs: 45, fat: 16 });
    return ok({});
  }
  if (url.endsWith('/scan')) {
    // alternates between a confident and an unsure result so you can see both states
    return ok(scanCount++ % 2 === 0
      ? { top: { label: 'Falafel', confidence: 0.91 }, alternatives: [] }
      : { top: { label: 'Chicken wings', confidence: 0.48 }, alternatives: [{ label: 'Fried chicken', confidence: 0.31 }, { label: 'Chicken curry', confidence: 0.12 }] });
  }
  if (url.endsWith('/workouts') && method === 'post') {
    const best = Math.max(...body.sets.map((s: { weight: number; reps: number }) => s.weight * (1 + s.reps / 30)));
    history.push({ date: 'Today', oneRepMax: Math.round(best * 10) / 10 });
    return ok({});
  }
  if (url.endsWith('/strength/progress')) return ok(history);
  return Promise.reject({ response: { status: 404 }, config: cfg });
}
