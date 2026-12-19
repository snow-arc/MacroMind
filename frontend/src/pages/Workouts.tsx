import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api, epley } from '../lib/api';

type SetRow = { weight: number; reps: number };
type Point = { date: string; oneRepMax: number };

export default function Workouts() {
  const [exercise, setExercise] = useState('Bench press');
  const [weight, setWeight] = useState(60);
  const [reps, setReps] = useState(8);
  const [sets, setSets] = useState<SetRow[]>([]);
  const progress = useQuery({
    queryKey: ['strength', exercise],
    queryFn: async () => (await api.get<Point[]>('/strength/progress', { params: { exercise } })).data,
  });
  const save = useMutation({
    mutationFn: () => api.post('/workouts', { exercise, sets }),
    onSuccess: () => { setSets([]); progress.refetch(); },
  });
  const best = sets.length ? Math.max(...sets.map((s) => epley(s.weight, s.reps))) : 0;

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Workouts</h1>
      <section className="card space-y-3">
        <label className="block text-sm font-medium">Exercise
          <input className="input mt-1" value={exercise} onChange={(e) => setExercise(e.target.value)} />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="text-sm font-medium">Weight (kg)
            <input className="input mt-1" type="number" min={0} value={weight} onChange={(e) => setWeight(+e.target.value)} /></label>
          <label className="text-sm font-medium">Reps
            <input className="input mt-1" type="number" min={1} value={reps} onChange={(e) => setReps(+e.target.value)} /></label>
        </div>
        <p className="text-sm">Estimated 1RM for this set: <b>{epley(weight, reps).toFixed(1)} kg</b> (Epley)</p>
        <button className="btn-quiet" onClick={() => setSets([...sets, { weight, reps }])}>Add set</button>
        {sets.length > 0 && (
          <>
            <ul className="text-sm">{sets.map((s, i) => <li key={i}>Set {i + 1}: {s.weight} kg × {s.reps}</li>)}</ul>
            <p className="text-sm">Best estimated 1RM this session: <b>{best.toFixed(1)} kg</b></p>
            <button className="btn" onClick={() => save.mutate()} disabled={save.isPending}>Save workout</button>
          </>
        )}
        {save.isError && <p role="alert">Couldn’t save the workout. Try again.</p>}
      </section>
      <section className="card">
        <h2 className="mb-3 font-bold">{exercise}: estimated 1RM over time</h2>
        {progress.data?.length ? (
          <div className="h-56"><ResponsiveContainer><LineChart data={progress.data}><XAxis dataKey="date" /><YAxis /><Tooltip />
            <Line dataKey="oneRepMax" stroke="#1F5C46" strokeWidth={2} dot /></LineChart></ResponsiveContainer></div>
        ) : <p>No history for this exercise yet. Save a workout to start the chart.</p>}
      </section>
    </div>
  );
}
