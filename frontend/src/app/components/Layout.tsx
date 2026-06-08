import { Outlet, NavLink, Link, useLocation } from "react-router";
import {
  LayoutDashboard,
  CalendarDays,
  Apple,
  ShoppingCart,
  TrendingUp,
  Activity,
  Dumbbell,
  Moon,
  Sun,
  ChevronRight,
  CloudOff,
} from "lucide-react";
import { motion, AnimatePresence } from "motion/react";
import { useTheme } from "../contexts/ThemeContext";
import { useEffect, useState } from "react";
import { getProfile } from "../utils/storage";
import { BrandLockup } from "./brand/BrandMark";

interface NavItem {
  to: string;
  label: string;
  icon: typeof LayoutDashboard;
  end?: boolean;
}

interface NavSection {
  label: string;
  accentClass: string;
  items: NavItem[];
}

const navSections: NavSection[] = [
  {
    label: "Overview",
    accentClass: "text-sidebar-foreground/40",
    items: [{ to: "/", label: "Dashboard", icon: LayoutDashboard, end: true }],
  },
  {
    label: "Nutrition",
    accentClass: "text-[#3fcdbd]",
    items: [
      { to: "/meal-planner", label: "Meal Planner", icon: CalendarDays },
      { to: "/tracker", label: "Macro Tracker", icon: Apple },
      { to: "/grocery", label: "Grocery List", icon: ShoppingCart },
    ],
  },
  {
    label: "Training",
    accentClass: "text-[#ff9d57]",
    items: [
      { to: "/strength", label: "Strength", icon: Dumbbell },
      { to: "/progress", label: "Progress", icon: TrendingUp },
      { to: "/inbody", label: "InBody", icon: Activity },
    ],
  },
];

export function Layout() {
  const { theme, toggleTheme } = useTheme();
  const [profile, setProfile] = useState<any>(null);
  const location = useLocation();

  useEffect(() => {
    setProfile(getProfile());
    const interval = setInterval(() => {
      setProfile(getProfile());
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen bg-background">
      {/* Sidebar */}
      <aside className="w-72 bg-sidebar flex flex-col shrink-0">
        <div className="px-6 pt-7 pb-6">
          <BrandLockup />
        </div>

        <nav className="flex-1 px-4 space-y-6 overflow-y-auto">
          {navSections.map((section) => (
            <div key={section.label}>
              <p className={`px-3 mb-2 text-[11px] font-semibold uppercase tracking-[0.14em] ${section.accentClass}`}>
                {section.label}
              </p>
              <div className="space-y-1">
                {section.items.map(({ to, label, icon: Icon, end }) => (
                  <NavLink
                    key={to}
                    to={to}
                    end={end}
                    className={({ isActive }) =>
                      `group relative flex items-center gap-3 px-3.5 py-2.5 rounded-xl transition-all duration-200 ${
                        isActive
                          ? "bg-sidebar-primary text-sidebar-primary-foreground shadow-[0_6px_18px_-6px_rgba(31,179,163,0.55)]"
                          : "text-sidebar-foreground/75 hover:bg-sidebar-accent hover:text-sidebar-foreground"
                      }`
                    }
                  >
                    {({ isActive }) => (
                      <>
                        <Icon className="w-[18px] h-[18px]" strokeWidth={isActive ? 2.4 : 2} />
                        <span className="text-sm">{label}</span>
                        {isActive && (
                          <motion.span
                            layoutId="nav-active-dot"
                            className="ml-auto w-1.5 h-1.5 rounded-full bg-sidebar-primary-foreground/80"
                            transition={{ type: "spring", stiffness: 500, damping: 35 }}
                          />
                        )}
                      </>
                    )}
                  </NavLink>
                ))}
              </div>
            </div>
          ))}
        </nav>

        <div className="p-4 mt-2 space-y-2.5">
          <button
            onClick={toggleTheme}
            className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-sidebar-accent hover:bg-white/[0.1] text-sidebar-foreground rounded-xl transition-colors duration-200"
          >
            {theme === "light" ? (
              <>
                <Moon className="w-4 h-4" />
                <span className="text-sm">Dark mode</span>
              </>
            ) : (
              <>
                <Sun className="w-4 h-4" />
                <span className="text-sm">Light mode</span>
              </>
            )}
          </button>
          <div className="flex items-start gap-2.5 px-3.5 py-3 rounded-xl bg-white/[0.04] border border-sidebar-border">
            <CloudOff className="w-4 h-4 mt-0.5 text-sidebar-foreground/45 shrink-0" />
            <p className="text-xs leading-relaxed text-sidebar-foreground/55">
              Running on local storage. Connect Supabase to sync across devices.
            </p>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto flex flex-col">
        {/* Top Header with Profile */}
        <header className="bg-card/80 backdrop-blur-sm border-b border-border px-8 py-3.5 flex items-center justify-end sticky top-0 z-10">
          <Link
            to="/profile"
            className="group flex items-center gap-3 pl-3 pr-4 py-1.5 rounded-full hover:bg-secondary transition-colors duration-200"
          >
            <div className="w-9 h-9 rounded-full bg-gradient-to-br from-navy to-teal flex items-center justify-center text-white text-sm font-display font-semibold shadow-sm">
              {(profile?.name?.[0] || "G").toUpperCase()}
            </div>
            <div className="text-left">
              <div className="text-sm font-medium text-foreground leading-tight">
                {profile?.name || "Guest User"}
              </div>
              <div className="text-xs text-muted-foreground">
                {profile ? "View profile" : "Set up profile"}
              </div>
            </div>
            <ChevronRight className="w-4 h-4 text-muted-foreground/0 group-hover:text-muted-foreground/60 -ml-1 group-hover:ml-0 transition-all duration-200" />
          </Link>
        </header>

        {/* Page Content */}
        <div className="flex-1 overflow-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}
