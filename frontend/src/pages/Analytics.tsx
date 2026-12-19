import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Bar, BarChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../lib/api';

type Data = { target: number; avgCalories: number; bestDay: string; bestNote: string; daysOnTarget: number; total: number; adherence: number; proteinAvg: number; proteinPct: number;
  days: { label: string; calories: number; protein: number; carbs: number; fat: number }[] };

export default function Analytics() {
  const [range, setRange] = useState<'weekly' | 'monthly'>('weekly');
  const { data: d, isLoading, isError } = useQuery({ queryKey: ['analytics', range], queryFn: async () => (await api.get<Data>('/analytics', { params: { range } })).data });
  const kpi = [
    { l: 'Avg calories', v: d?.avgCalories.toLocaleString(), s: `/ ${d?.target.toLocaleString()} target`, c: 'text-teal' },
    { l: 'Best day', v: d?.bestDay, s: d?.bestNote, c: 'text-ok' },
    { l: 'Days on target', v: `${d?.daysOnTarget}/${d?.total}`, s: `${d?.adherence}% adherence`, c: 'text-navy' },
    { l: 'Protein avg', v: `${d?.proteinAvg}g`, s: `${d?.proteinPct}% of target`, c: 'text-orange' },
  ];
  return (
    <div className="space-y-6">
      <div className="flex gap-6 border-b border-line">
        {(['weekly', 'monthly'] as const).map((r) => (
          <button key={r} onClick={() => setRange(r)} className={`-mb-px border-b-2 px-1 pb-2 text-sm font-semibold capitalize ${range === r ? 'border-navy text-navy' : 'border-transparent text-slate-400'}`}>{r}</button>))}
      </div>
      {isLoading && <p>Loading analytics…</p>}
      {isError && <p role="alert">Couldn’t load analytics. Check that the API is running.</p>}
      {d && (<>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{kpi.map((k) => (
          <section key={k.l} className="card"><p className="eyebrow">{k.l}</p><p className={`mt-1 text-3xl font-bold ${k.c}`}>{k.v}</p><p className="text-xs text-slate-500">{k.s}</p></section>))}</div>
        <div className="grid gap-4 lg:grid-cols-2">
          <section className="card"><h2 className="mb-3 font-bold">Calories · target vs actual</h2>
            <div className="h-64"><ResponsiveContainer><BarChart data={d.days}><CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} /><XAxis dataKey="label" fontSize={12} /><YAxis fontSize={12} /><Tooltip />
              <ReferenceLine y={d.target} stroke="#E65100" strokeDasharray="5 4" strokeWidth={2} /><Bar dataKey="calories" name="Actual" fill="#00897B" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer></div></section>
          <section className="card"><h2 className="mb-3 font-bold">Macros per day (g)</h2>
            <div className="h-64"><ResponsiveContainer><BarChart data={d.days}><CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} /><XAxis dataKey="label" fontSize={12} /><YAxis fontSize={12} /><Tooltip />
              <Bar dataKey="carbs" name="Carbs" stackId="m" fill="#00897B" /><Bar dataKey="protein" name="Protein" stackId="m" fill="#E65100" /><Bar dataKey="fat" name="Fat" stackId="m" fill="#F57C00" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer></div></section>
        </div></>)}
    </div>
  );
}
