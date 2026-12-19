import { useQuery } from '@tanstack/react-query';
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../lib/api';

type Balance = { a: string; b: string; aKg: number; bKg: number; aNote: string; bNote: string; ratio: number; imbalance: boolean };
type Overview = { level: string; bwRatio: number; percentile: number; weeks: number; leanRatio?: number;
  lifts: { name: string; oneRepMax: number; change: number }[];
  series: { date: string; bench: number; squat: number; deadlift: number }[]; balance: Balance[]; recommendations: string[] };

export default function Strength() {
  const { data: d, isLoading, isError } = useQuery({ queryKey: ['strength-overview'], queryFn: async () => (await api.get<Overview>('/strength/overview')).data });
  if (isLoading) return <p>Loading strength data…</p>;
  if (isError || !d) return <p role="alert">Couldn’t load strength data. Check that the API is running.</p>;
  return (
    <div className="space-y-6">
      <p className="text-sm text-slate-500">{d.level} · {d.weeks} weeks tracked</p>
      <div className="grid gap-4 md:grid-cols-4">
        <section className="relative overflow-hidden rounded-xl bg-navy p-5 text-white"><p className="eyebrow text-slate-300">Strength level</p>
          <p className="mt-1 text-2xl font-extrabold uppercase">{d.level}</p><p className="mt-1 text-xs text-slate-300">{d.bwRatio}× bodyweight bench · top {d.percentile}% for your age</p>
          {d.leanRatio != null && <p className="mt-1 text-xs text-slate-300">{d.leanRatio}× lean muscle mass (InBody)</p>}</section>
        {d.lifts.map((l) => (
          <section key={l.name} className="card"><p className="eyebrow">{l.name} · 1RM</p><p className="mt-1 text-3xl font-bold text-orange">{l.oneRepMax} kg</p>
            <p className={`text-xs font-medium ${l.change > 0 ? 'text-ok' : 'text-slate-500'}`}>{l.change > 0 ? `↑ +${l.change} kg this week` : '— no change'}</p></section>))}
      </div>
      <div className="grid gap-4 lg:grid-cols-[1.4fr_1fr]">
        <section className="card"><h2 className="mb-3 font-bold">1RM progression · last {d.weeks} weeks</h2>
          <div className="h-64"><ResponsiveContainer><LineChart data={d.series}><CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} /><XAxis dataKey="date" fontSize={12} /><YAxis fontSize={12} domain={['dataMin - 10', 'dataMax + 10']} /><Tooltip />
            <Line dataKey="deadlift" name="Deadlift" stroke="#1B2D4B" strokeWidth={2} dot={false} /><Line dataKey="squat" name="Squat" stroke="#00897B" strokeWidth={2} dot={false} /><Line dataKey="bench" name="Bench" stroke="#E65100" strokeWidth={2} dot={false} /></LineChart></ResponsiveContainer></div></section>
        <section className="card"><h2 className="font-bold">Muscle balance</h2><p className="mb-4 text-xs text-slate-500">Head-to-head comparison · 0.8–1.2 considered balanced</p>
          <div className="space-y-5">{d.balance.map((b) => (
            <div key={b.a + b.b}><div className="flex items-center justify-between text-sm"><span><b>{b.a}</b> <span className="text-slate-400">vs</span> <b>{b.b}</b></span>
              <span className="flex items-center gap-2">ratio <b className={b.imbalance ? 'text-red-600' : ''}>{b.ratio.toFixed(2)}</b>{b.imbalance && <span className="rounded-full bg-red-50 px-2 py-0.5 text-[10px] font-bold text-red-600">IMBALANCE</span>}</span></div>
              <div className="mt-1.5 flex items-center gap-2 text-sm font-semibold"><span className="w-14 text-right">{b.aKg} kg</span>
                <div className="flex h-3.5 flex-1 overflow-hidden rounded"><div className="bg-orange" style={{ width: `${(b.aKg / (b.aKg + b.bKg)) * 100}%` }} /><div className="flex-1 border-l-2 border-white bg-teal" /></div><span className="w-14">{b.bKg} kg</span></div>
              <div className="flex justify-between text-[11px] text-slate-400"><span>{b.aNote}</span><span>{b.bNote}</span></div></div>))}</div></section>
      </div>
      <section className="card"><h2 className="mb-2 font-bold">Recommendations</h2>
        <ul className="list-disc space-y-1 pl-5 text-sm">{d.recommendations.map((r) => <li key={r}>{r}</li>)}</ul></section>
    </div>
  );
}
