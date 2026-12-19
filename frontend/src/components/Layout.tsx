import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { BarChart3, Bell, Calendar, Camera, Dumbbell, LayoutDashboard, LogOut, Plus, TrendingUp, Utensils } from 'lucide-react';
import { setTokens } from '../lib/api';

const items = [
  { to: '/', label: 'Dashboard', title: 'Today', icon: LayoutDashboard },
  { to: '/foods', label: 'Log Meal', title: 'Log meal', icon: Utensils },
  { to: '/scan', label: 'AI Scanner', title: 'AI scanner', icon: Camera },
  { to: '/workouts', label: 'Workout', title: 'Workout', icon: Dumbbell },
  { to: '/strength', label: 'Strength', title: 'Strength', icon: TrendingUp },
  { to: '/analytics', label: 'Analytics', title: 'Analytics', icon: BarChart3 },
];
const mobile = [
  { to: '/', label: 'Today', icon: LayoutDashboard }, { to: '/foods', label: 'Log', icon: Utensils },
  { to: '/scan', label: 'Scan', icon: Camera }, { to: '/workouts', label: 'Lift', icon: Dumbbell },
  { to: '/analytics', label: 'More', icon: BarChart3 },
];

export default function Layout() {
  const { pathname } = useLocation();
  const nav = useNavigate();
  const cur = items.find((i) => (i.to === '/' ? pathname === '/' : pathname.startsWith(i.to)));
  const date = new Date().toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
  return (
    <div className="min-h-screen md:grid md:grid-cols-[240px_1fr]">
      <aside className="hidden flex-col justify-between border-r border-line bg-white md:flex">
        <div>
          <div className="border-b border-line p-5"><img src="/macromind-logo.svg" alt="MacroMind" className="h-8" /></div>
          <nav className="space-y-1 p-3">
            {items.map(({ to, label, icon: I }) => (
              <NavLink key={to} to={to} end={to === '/'}
                className={({ isActive }) => `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium ${isActive ? 'bg-navy text-white' : 'text-slate-500 hover:bg-slate-100'}`}>
                <I size={16} />{label}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="flex items-center gap-3 border-t border-line p-4">
          <span className="h-8 w-8 rounded-full bg-slate-200" />
          <div className="min-w-0 flex-1 text-xs"><p className="font-semibold">Ahmad Q.</p><p className="truncate text-slate-500">ahmad@just.edu.jo</p></div>
          <button aria-label="Sign out" onClick={() => { setTokens(); nav('/login'); }}><LogOut size={16} /></button>
        </div>
      </aside>
      <div className="min-w-0">
        <header className="flex items-center justify-between border-b border-line bg-white px-5 py-3 md:px-8">
          <p className="flex items-center gap-2 font-bold"><img src="/macromind-mark.svg" alt="MacroMind" className="h-7 w-7 md:hidden" />{cur?.title ?? 'MacroMind'} <span className="hidden text-sm font-normal text-slate-500 sm:inline">· {date}</span></p>
          <div className="flex items-center gap-2">
            <span className="hidden items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm text-slate-600 sm:flex"><Calendar size={14} />Today · {date}</span>
            <button aria-label="Notifications" className="relative rounded-lg bg-slate-100 p-2"><Bell size={16} /><span className="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-orange" /></button>
            <Link to="/foods" className="btn"><Plus size={14} />Meal</Link>
            <Link to="/workouts" className="btn-orange"><Plus size={14} />Set</Link>
          </div>
        </header>
        <main className="mx-auto w-full max-w-6xl p-5 pb-28 md:p-8"><Outlet /></main>
      </div>
      <nav className="fixed inset-x-0 bottom-0 grid grid-cols-5 items-end border-t border-line bg-white md:hidden">
        {mobile.map(({ to, label, icon: I }) => (
          <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => `flex flex-col items-center gap-0.5 py-2 text-xs font-medium ${isActive ? 'text-navy' : 'text-slate-400'}`}>
            {label === 'Scan'
              ? <span className="-mt-6 grid h-12 w-12 place-items-center rounded-full bg-teal text-white shadow-lg"><I size={20} /></span>
              : <I size={18} />}
            {label}
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
