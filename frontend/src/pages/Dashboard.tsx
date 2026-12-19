import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { Dumbbell, Utensils } from 'lucide-react';
import { api } from '../lib/api';

type Today = { calories: number; calorieTarget: number; protein: number; carbs: number; fat: number;
  proteinTarget: number; carbsTarget: number; fatTarget: number; netCarbs?: number;
  meals: { id: string; name: string; calories: number; type: string }[];
  strength: { level: string; bwRatio: number; tonnage: number; lifts: number; note: string; prs: { name: string; oneRepMax: number; change: number }[] } };

function Ring({ value, max }: { value: number; max: number }) {
  const r = 52, c = 2 * Math.PI * r, p = Math.min(1, value / max);
  return (
    <div className="relative h-36 w-36 shrink-0">
      <svg viewBox="0 0 120 120" className="-rotate-90"><circle cx="60" cy="60" r={r} fill="none" stroke="#E2E8F0" strokeWidth="10" />
        <circle cx="60" cy="60" r={r} fill="none" stroke="#00897B" strokeWidth="10" strokeLinecap="round" strokeDasharray={`${c * p} ${c}`} /></svg>
      <div className="absolute inset-0 grid place-content-center text-center"><span className="eyebrow">Calories</span>
        <span className="text-2xl font-bold">{value.toLocaleString()}</span><span className="text-xs text-slate-500">/ {max.toLocaleString()} kcal</span>
        <span className="text-xs font-semibold text-teal">{Math.max(0, max - value)} kcal left</span></div>
    </div>
  );
}
const Prog = ({ v, max, color }: { v: number; max: number; color: string }) =>
  <div className="mt-2 h-1.5 rounded-full bg-slate-100"><div className="h-1.5 rounded-full" style={{ width: `${Math.min(100, (v / max) * 100)}%`, background: color }} /></div>;

export default function Dashboard() {
  const { data: d, isLoading, isError } = useQuery({ queryKey: ['today'], queryFn: async () => (await api.get<Today>('/dashboard/today')).data });
  if (isLoading) return <p>Loading today’s numbers…</p>;
  if (isError || !d) return <p role="alert">Couldn’t load your dashboard. Check that the API is running at the URL in your .env file.</p>;
  const macros = [{ n: 'Protein', v: d.protein, t: d.proteinTarget, c: '#E65100' }, { n: 'Carbs', v: d.carbs, t: d.carbsTarget, c: '#00897B' }, { n: 'Fat', v: d.fat, t: d.fatTarget, c: '#F57C00' }];
  const top = Math.max(...d.strength.prs.map((p) => p.oneRepMax));
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold md:hidden">Hi, Ahmad</h1>
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-4">
          <p className="flex items-center gap-2 rounded-lg bg-teal/10 px-3 py-2 text-xs font-bold uppercase tracking-wider text-teal"><Utensils size={14} />Nutrition</p>
          <section className="card flex items-center gap-6"><Ring value={d.calories} max={d.calorieTarget} />
            <div className="hidden sm:block"><p className="eyebrow text-teal">Daily intake</p><p className="text-2xl font-bold">{d.calories.toLocaleString()} <span className="text-base font-normal text-slate-500">/ {d.calorieTarget.toLocaleString()} kcal</span></p>
              <p className="text-sm font-semibold text-teal">{Math.max(0, d.calorieTarget - d.calories)} kcal headroom</p>
              {d.netCarbs != null && <p className="mt-1 text-xs text-slate-500">Net carbs {d.netCarbs} g</p>}</div></section>
          <div className="grid grid-cols-3 gap-3">
            {macros.map((m) => (
              <div key={m.n} className="card p-4"><div className="flex justify-between"><span className="text-[11px] font-bold uppercase" style={{ color: m.c }}>{m.n}</span><span className="text-xs text-slate-400">{Math.round((m.v / m.t) * 100)}%</span></div>
                <p className="mt-1 text-xl font-bold">{m.v}g <span className="text-xs font-normal text-slate-500">/ {m.t}g</span></p><Prog v={m.v} max={m.t} color={m.c} /></div>))}
          </div>
        </div>
        <div className="space-y-4">
          <p className="flex items-center gap-2 rounded-lg bg-orange/10 px-3 py-2 text-xs font-bold uppercase tracking-wider text-orange"><Dumbbell size={14} />Strength</p>
          <Link to="/strength" className="card flex items-center gap-6">
            <span className="grid h-28 w-28 shrink-0 place-content-center rounded-full bg-orange/10 text-center"><span className="eyebrow text-orange">Level</span>
              <span className="text-xl font-bold text-orange">{d.strength.level.slice(0, 3).toUpperCase()}.</span><span className="text-xs text-slate-500">{d.strength.bwRatio}× BW</span></span>
            <div><p className="eyebrow text-orange">Total tonnage today</p><p className="text-2xl font-bold">{d.strength.tonnage.toLocaleString()} <span className="text-base font-normal text-slate-500">kg lifted</span></p>
              <p className="text-sm font-semibold text-orange">{d.strength.lifts} lifts · {d.strength.note}</p></div></Link>
          <div className="grid grid-cols-3 gap-3">
            {d.strength.prs.map((p) => (
              <div key={p.name} className="card p-4"><div className="flex justify-between"><span className="text-[11px] font-bold uppercase text-orange">{p.name}</span><span className="text-xs font-semibold text-ok">+{p.change}%</span></div>
                <p className="mt-1 text-xl font-bold">{p.oneRepMax} kg</p><p className="text-xs text-slate-500">1RM</p><Prog v={p.oneRepMax} max={top} color="#E65100" /></div>))}
          </div>
        </div>
      </div>
      <section className="card">
        <div className="mb-3 flex items-center justify-between"><h2 className="font-bold">Today’s meals</h2><Link to="/foods" className="btn-navy py-1.5">+ Add meal</Link></div>
        {d.meals.length === 0 ? <p>Nothing logged yet. Search a food or scan a meal to start.</p> :
          <ul className="divide-y divide-line">{d.meals.map((m) => (
            <li key={m.id} className="flex items-center justify-between py-2.5"><div><p className="eyebrow">{m.type}</p><p className="text-sm font-medium">{m.name}</p></div><span className="font-semibold">{m.calories} kcal</span></li>))}</ul>}
      </section>
    </div>
  );
}
