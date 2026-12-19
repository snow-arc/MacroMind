import { useEffect, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

type Food = { id: string; name: string; brand?: string; calories: number; protein: number; carbs: number; fat: number };

export default function Foods() {
  const qc = useQueryClient();
  const [q, setQ] = useState('');
  const [debounced, setDebounced] = useState('');
  useEffect(() => { const t = setTimeout(() => setDebounced(q.trim()), 250); return () => clearTimeout(t); }, [q]);
  const { data = [], isFetching } = useQuery({
    queryKey: ['foods', debounced], enabled: debounced.length > 1,
    queryFn: async () => (await api.get<Food[]>('/foods/search', { params: { q: debounced } })).data,
  });
  const log = useMutation({
    mutationFn: (f: Food) => api.post('/meals', { foodId: f.id, servings: 1 }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['today'] }),
  });
  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-bold">Log food</h1>
      <input className="input" placeholder="Search foods, e.g. hummus" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search foods" />
      {isFetching && <p className="text-sm">Searching…</p>}
      {debounced.length > 1 && !isFetching && data.length === 0 && <p>No matches for “{debounced}”. Try a shorter name.</p>}
      <ul className="space-y-2">
        {data.map((f) => (
          <li key={f.id} className="card flex items-center justify-between">
            <div><p className="font-medium">{f.name}{f.brand && <span className="font-normal"> · {f.brand}</span>}</p>
              <p className="text-sm">{f.calories} kcal · P {f.protein} · C {f.carbs} · F {f.fat}</p></div>
            <button className="btn" onClick={() => log.mutate(f)} disabled={log.isPending}>Add</button>
          </li>
        ))}
      </ul>
      {log.isSuccess && <p role="status">Added to today.</p>}
      {log.isError && <p role="alert">Couldn’t add that food. Try again.</p>}
    </div>
  );
}
