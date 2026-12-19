import { FormEvent, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Eye, EyeOff } from 'lucide-react';
import { api, setTokens } from '../lib/api';

export default function Login() {
  const nav = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [show, setShow] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(e: FormEvent) {
    e.preventDefault(); setBusy(true); setError('');
    try { const { data } = await api.post('/auth/login', { email, password }); setTokens(data.accessToken, data.refreshToken); nav('/'); }
    catch { setError('Email or password is incorrect. Check both and try again.'); }
    finally { setBusy(false); }
  }
  return (
    <div className="grid min-h-screen md:grid-cols-2">
      <section className="flex flex-col justify-between bg-navy p-8 text-white md:p-12">
        <img src="/macromind-logo-white.svg" alt="MacroMind" className="h-9 self-start" />
        <svg viewBox="0 0 300 220" className="my-8 hidden w-72 md:block" fill="none" strokeWidth="2">
          <circle cx="70" cy="50" r="38" stroke="#00897B" /><circle cx="230" cy="50" r="38" stroke="#E65100" />
          <circle cx="150" cy="150" r="48" stroke="#fff" strokeDasharray="4 4" />
          <path d="M108 50H192" stroke="#94A3B8" strokeDasharray="4 4" /><path d="M90 82L130 112M210 82L170 112" stroke="#94A3B8" />
          <g fill="currentColor" stroke="none" fontSize="14" fontWeight="600" textAnchor="middle">
            <text x="70" y="55" fill="#00897B">nutrition</text><text x="230" y="55" fill="#E65100">strength</text><text x="150" y="155">you</text></g>
        </svg>
        <div><h1 className="text-3xl font-bold leading-tight md:text-4xl">Your nutrition and strength, unified.</h1>
          <p className="mt-3 text-slate-300">One dashboard for the two halves of body composition.</p>
          <p className="mt-1 text-xs text-slate-400">AI491 · Graduation Project · JUST</p></div>
      </section>
      <section className="grid place-items-center p-8">
        <form onSubmit={submit} className="w-full max-w-sm space-y-5">
          <div><h2 className="text-3xl font-bold">Welcome back</h2><p className="text-slate-500">Log in to continue.</p></div>
          <label className="block"><span className="eyebrow">Email</span>
            <input className="input mt-1.5" type="email" required placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} /></label>
          <label className="block"><span className="eyebrow">Password</span>
            <span className="relative mt-1.5 block">
              <input className="input pr-10" type={show ? 'text' : 'password'} required value={password} onChange={(e) => setPassword(e.target.value)} />
              <button type="button" aria-label={show ? 'Hide password' : 'Show password'} onClick={() => setShow(!show)} className="absolute right-3 top-3 text-slate-400">{show ? <EyeOff size={16} /> : <Eye size={16} />}</button>
            </span></label>
          {error && <p role="alert" className="text-sm text-amber-warn">{error}</p>}
          <button className="btn-navy w-full py-3" disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
        </form>
      </section>
    </div>
  );
}
