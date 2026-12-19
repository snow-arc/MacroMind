import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Camera, Check, Upload, X } from 'lucide-react';
import { api } from '../lib/api';

type Per100 = { kcal: number; protein: number; carbs: number; fat: number };
type Pred = { label: string; confidence: number; per100: Per100 };
type ScanResult = { top: Pred; alternatives: Pred[] };
const THRESHOLD = 0.65;
const MEALS = ['Breakfast', 'Lunch', 'Dinner', 'Snack'];

export default function Scanner() {
  const qc = useQueryClient();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [preview, setPreview] = useState<string>();
  const [res, setRes] = useState<ScanResult>();
  const [pick, setPick] = useState<Pred>();
  const [grams, setGrams] = useState(180);
  const [meal, setMeal] = useState('Lunch');
  const [showAlt, setShowAlt] = useState(false);
  const scan = useMutation({
    mutationFn: async (file: File) => { const b = new FormData(); b.append('image', file); return (await api.post<ScanResult>('/scan', b, { timeout: 15000 })).data; },
    onSuccess: (r) => { setRes(r); setPick(r.top); setShowAlt(r.top.confidence < THRESHOLD); setStep(2); },
  });
  const f = grams / 100, x = (n: number) => Math.round(n * f * 10) / 10;
  const save = useMutation({
    mutationFn: () => api.post('/meals', { scannedLabel: pick!.label, grams, mealType: meal, kcal: Math.round(x(pick!.per100.kcal)), protein: x(pick!.per100.protein), carbs: x(pick!.per100.carbs), fat: x(pick!.per100.fat) }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['today'] }); setStep(3); },
  });
  const onFile = (e: React.ChangeEvent<HTMLInputElement>) => { const file = e.target.files?.[0]; if (file) { setPreview(URL.createObjectURL(file)); scan.mutate(file); } };
  const reset = () => { setStep(1); setPreview(undefined); setRes(undefined); setPick(undefined); setGrams(180); scan.reset(); save.reset(); };
  const pill = (n: number, label: string) => (
    <span key={n} className={`rounded-full px-3 py-1 text-xs font-semibold ${step === n ? 'bg-navy text-white' : 'bg-slate-100 text-slate-500'}`}>{n}. {label}</span>);

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <div className="flex items-center gap-2">{pill(1, 'Upload')}{pill(2, 'Confirm')}{pill(3, 'Log')}</div>
      {step === 1 && (
        <section className="rounded-2xl border-2 border-dashed border-slate-300 bg-white p-10 text-center">
          <span className="mx-auto grid h-16 w-16 place-items-center rounded-full bg-teal/10 text-teal"><Camera /></span>
          <h1 className="mt-4 text-2xl font-bold">Upload a food photo</h1>
          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">Drop an image or use your camera. Our model returns a prediction with a confidence score — you always confirm before anything is logged.</p>
          <div className="mt-5 flex justify-center gap-3">
            <label className="btn cursor-pointer"><Upload size={14} />Choose file<input type="file" accept="image/*" className="sr-only" onChange={onFile} /></label>
            <label className="btn-quiet cursor-pointer"><Camera size={14} />Take photo<input type="file" accept="image/*" capture="environment" className="sr-only" onChange={onFile} /></label>
          </div>
          <p className="mt-3 text-xs text-slate-400">JPG / PNG / HEIC · up to 8 MB</p>
          {scan.isPending && <p role="status" className="mt-4 text-sm">Analysing your photo. This can take a few seconds.</p>}
          {scan.isError && <p role="alert" className="mt-4 text-sm text-amber-warn">The scan failed. Try a clearer photo, or log the food by search instead.</p>}
        </section>)}
      {step === 2 && res && pick && (
        <section className="card space-y-4">
          <div className="flex items-center justify-between"><div className="flex items-center gap-2"><button aria-label="Cancel" onClick={reset}><X size={18} /></button><h1 className="font-bold">AI scanner</h1></div>
            <span className={`rounded-full px-3 py-1 text-xs font-bold text-white ${pick.confidence >= THRESHOLD ? 'bg-ok' : 'bg-amber-warn'}`}>{Math.round(pick.confidence * 100)}%</span></div>
          {preview && <img src={preview} alt="Uploaded meal" className="h-52 w-full rounded-xl object-cover" />}
          <div><p className="eyebrow text-teal">Prediction</p><p className="text-2xl font-bold">{pick.label}</p><p className="text-sm text-slate-500">FoodVision-v2 · USDA matched</p></div>
          {pick.confidence < THRESHOLD && <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-warn">Not sure about this one. Pick the closest match below.</p>}
          <div className="grid grid-cols-4 gap-2 text-center">
            {[['Kcal', Math.round(x(pick.per100.kcal)), 'text-teal'], ['Protein', x(pick.per100.protein), 'text-orange'], ['Carbs', x(pick.per100.carbs), 'text-slate-500'], ['Fat', x(pick.per100.fat), 'text-fat']].map(([l, v, c]) => (
              <div key={l as string} className="rounded-xl border border-line py-3"><p className={`text-[11px] font-bold uppercase ${c}`}>{l}</p><p className="text-xl font-bold">{v}</p></div>))}
          </div>
          <label className="block"><span className="eyebrow">Quantity (g)</span><input className="input mt-1.5" type="number" min={1} value={grams} onChange={(e) => setGrams(Math.max(1, +e.target.value))} /></label>
          <div><p className="eyebrow mb-1.5">Meal</p><div className="grid grid-cols-4 rounded-lg bg-slate-100 p-1">
            {MEALS.map((m) => <button key={m} onClick={() => setMeal(m)} className={`rounded-md py-2 text-sm font-medium ${meal === m ? 'bg-navy text-white' : 'text-slate-500'}`}>{m}</button>)}</div></div>
          {showAlt && <div role="radiogroup" className="space-y-1 rounded-lg border border-line p-3">
            {[res.top, ...res.alternatives].map((p) => (
              <label key={p.label} className="flex items-center gap-2 text-sm"><input type="radio" name="pred" checked={pick.label === p.label} onChange={() => setPick(p)} />{p.label}<span className="text-slate-400">{Math.round(p.confidence * 100)}%</span></label>))}</div>}
          <button className="btn w-full py-3" disabled={save.isPending} onClick={() => save.mutate()}><Check size={16} />Confirm &amp; log</button>
          <button className="block w-full text-center text-sm text-slate-500" onClick={() => setShowAlt(!showAlt)}>Not correct?</button>
          {save.isError && <p role="alert" className="text-sm text-amber-warn">Couldn’t log this meal. Try again.</p>}
        </section>)}
      {step === 3 && (
        <section className="card py-10 text-center"><span className="mx-auto grid h-14 w-14 place-items-center rounded-full bg-ok text-white"><Check /></span>
          <h1 className="mt-4 text-2xl font-bold">Logged to {meal.toLowerCase()}</h1><p className="text-slate-500">{pick?.label} · {grams} g</p>
          <button className="btn mt-5" onClick={reset}>Scan another</button></section>)}
    </div>
  );
}
