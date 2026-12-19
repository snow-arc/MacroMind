// Extra fake endpoints for the redesigned screens. Used by mock.ts.
import { meals } from './mock';

const per = (k: 'calories' | 'protein' | 'carbs' | 'fat') => meals.reduce((t, m) => t + (m[k] as number), 0);
const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const cal = [1850, 1920, 2089, 1680, 2010, 1790, 1950];
let scans = 0;

export function extraRoute(url: string, method: string, params: any, body: any): unknown | undefined {
  if (url.endsWith('/dashboard/today'))
    return { calories: per('calories'), calorieTarget: 2100, protein: per('protein'), carbs: per('carbs'), fat: per('fat'),
      proteinTarget: 160, carbsTarget: 240, fatTarget: 70, netCarbs: Math.max(0, per('carbs') - 8),
      meals: meals.map((m: any) => ({ id: m.id, name: m.name, calories: m.calories, type: m.type ?? (m.id === 'm0' ? 'Breakfast' : 'Snack') })),
      strength: { level: 'Intermediate', bwRatio: 1.52, tonnage: 4820, lifts: 3, note: 'push day',
        prs: [{ name: 'Bench', oneRepMax: 112.5, change: 5 }, { name: 'OHP', oneRepMax: 70, change: 2 }, { name: 'Row', oneRepMax: 95, change: 3 }] } };
  if (url.endsWith('/meals') && method === 'post' && body?.scannedLabel) {
    meals.push({ id: `m${meals.length}`, name: body.scannedLabel, calories: body.kcal, protein: body.protein, carbs: body.carbs, fat: body.fat, type: body.mealType } as any);
    return {};
  }
  if (url.endsWith('/scan'))
    return scans++ % 2 === 0
      ? { top: { label: 'Grilled chicken breast', confidence: 0.91, per100: { kcal: 165, protein: 31, carbs: 0, fat: 3.6 } }, alternatives: [] }
      : { top: { label: 'Chicken wings', confidence: 0.48, per100: { kcal: 203, protein: 30, carbs: 0, fat: 8 } },
          alternatives: [{ label: 'Fried chicken', confidence: 0.31, per100: { kcal: 246, protein: 24, carbs: 10, fat: 12 } },
                         { label: 'Chicken curry', confidence: 0.12, per100: { kcal: 150, protein: 13, carbs: 5, fat: 8 } }] };
  if (url.endsWith('/strength/overview'))
    return { level: 'Intermediate', bwRatio: 1.52, percentile: 30, weeks: 8, leanRatio: 2.1,
      lifts: [{ name: 'Bench', oneRepMax: 112.5, change: 5 }, { name: 'Squat', oneRepMax: 140, change: 2.5 }, { name: 'Deadlift', oneRepMax: 170, change: 0 }],
      series: ['W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8'].map((date, i) => ({ date, bench: 95 + i * 2.5, squat: 120 + i * 2.5, deadlift: 158 + i * 1.5 })),
      balance: [
        { a: 'Bench', b: 'Row', aKg: 112.5, bKg: 95, aNote: 'Push (chest)', bNote: 'Pull (back)', ratio: 0.8, imbalance: true },
        { a: 'Squat', b: 'Deadlift', aKg: 140, bKg: 170, aNote: 'Quad-dominant', bNote: 'Hip-dominant', ratio: 0.82, imbalance: false }],
      recommendations: ['Your row is 20% behind your bench. Add two sets of rows after each pressing day.',
        'Protein averages 86% of target. Add about 20 g a day to support the extra volume.'] };
  if (url.endsWith('/analytics')) {
    const monthly = params?.range === 'monthly';
    const rows = monthly ? ['W1', 'W2', 'W3', 'W4'].map((label, i) => ({ label, calories: [1930, 2010, 1880, 1960][i], protein: [135, 142, 130, 138][i], carbs: [220, 235, 210, 225][i], fat: [62, 66, 60, 64][i] }))
      : days.map((label, i) => ({ label, calories: cal[i], protein: 120 + i * 5, carbs: 200 + i * 6, fat: 55 + i * 2 }));
    const t = 2100, on = rows.filter((r) => Math.abs(r.calories - t) <= t * 0.1).length;
    const best = rows.reduce((a, b) => (Math.abs(b.calories - t) < Math.abs(a.calories - t) ? b : a));
    const pAvg = Math.round(rows.reduce((s, r) => s + r.protein, 0) / rows.length);
    return { target: t, avgCalories: Math.round(rows.reduce((s, r) => s + r.calories, 0) / rows.length), bestDay: best.label,
      bestNote: `${best.calories} kcal · within ${Math.round((Math.abs(best.calories - t) / t) * 100)}%`, daysOnTarget: on, total: rows.length,
      adherence: Math.round((on / rows.length) * 100), proteinAvg: pAvg, proteinPct: Math.round((pAvg / 160) * 100), days: rows };
  }
  return undefined;
}
