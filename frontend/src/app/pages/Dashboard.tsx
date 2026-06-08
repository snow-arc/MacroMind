import { useEffect, useState } from "react";
import { Link } from "react-router";
import { Target, Flame, TrendingUp, Apple, ChevronRight, Sparkles } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { motion } from "motion/react";
import { getProfile, getTodayMacros, getWeeklyProgress } from "../utils/storage";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

export function Dashboard() {
  const [profile, setProfile] = useState<any>(null);
  const [todayMacros, setTodayMacros] = useState<any>(null);
  const [weeklyData, setWeeklyData] = useState<any[]>([]);

  useEffect(() => {
    setProfile(getProfile());
    setTodayMacros(getTodayMacros());
    setWeeklyData(getWeeklyProgress());
  }, []);

  const dailyTarget = profile?.dailyCalories || 2000;
  const consumed = todayMacros?.calories || 0;
  const remaining = Math.max(0, dailyTarget - consumed);
  const progress = Math.min(100, (consumed / dailyTarget) * 100);
  const safeTarget = dailyTarget || 1;
  const ringRadius = 36;
  const ringCircumference = 2 * Math.PI * ringRadius;
  const metrics = [
    {
      label: "Daily Target",
      value: dailyTarget,
      unit: "calories",
      percent: 100,
      icon: Flame,
      colorClass: "text-primary",
      ringClass: "text-primary",
    },
    {
      label: "Consumed",
      value: consumed,
      unit: "calories",
      percent: Math.min(100, (consumed / safeTarget) * 100),
      icon: Apple,
      colorClass: "text-nutrition",
      ringClass: "text-nutrition",
    },
    {
      label: "Remaining",
      value: remaining,
      unit: "calories",
      percent: Math.min(100, (remaining / safeTarget) * 100),
      icon: Target,
      colorClass: "text-strength",
      ringClass: "text-strength",
    },
    {
      label: "Progress",
      value: `${Math.round(progress)}%`,
      unit: "of daily goal",
      percent: progress,
      icon: TrendingUp,
      colorClass: "text-[#5b8def]",
      ringClass: "text-[#5b8def]",
    },
  ];

  return (
    <div className="p-8">
      <motion.div
        initial="hidden"
        animate="show"
        variants={container}
        className="max-w-7xl mx-auto space-y-8"
      >
        {/* Header */}
        <motion.div variants={item} className="flex items-end justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-2xl font-display font-semibold text-foreground">
              {profile ? `Welcome back, ${profile.name || 'User'}` : 'Welcome to Macro Mind'}
            </h1>
            <p className="text-muted-foreground mt-1">
              {new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
            </p>
          </div>
          <div className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-full bg-gradient-to-r from-navy to-[#1f3a5f] text-white text-sm shadow-[0_8px_22px_-10px_rgba(26,46,74,0.55)]">
            <Sparkles className="w-4 h-4 text-[#3fcdbd]" />
            <span>Two goals, one rhythm — nutrition &amp; strength in sync</span>
          </div>
        </motion.div>

        {!profile && (
          <motion.div variants={item}>
            <Link
              to="/profile"
              className="group block p-6 surface-card surface-card-hover bg-nutrition-soft/70 dark:bg-nutrition-soft border-nutrition/15"
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-display font-medium text-foreground">Complete your profile</h3>
                  <p className="text-sm text-muted-foreground mt-1">
                    Set up your goals and preferences to get personalized meal plans
                  </p>
                </div>
                <span className="w-9 h-9 rounded-full bg-nutrition/15 flex items-center justify-center text-nutrition group-hover:translate-x-0.5 transition-transform">
                  <ChevronRight className="w-5 h-5" />
                </span>
              </div>
            </Link>
          </motion.div>
        )}

        {/* Key Metrics */}
        <motion.div variants={item} className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {metrics.map(({ label, value, unit, percent, icon: Icon, colorClass, ringClass }) => (
            <div key={label} className="surface-card surface-card-hover p-5">
              <div className="flex items-center justify-between mb-4">
                <span className="text-sm text-muted-foreground">{label}</span>
                <div className={`w-9 h-9 rounded-xl bg-secondary flex items-center justify-center ${colorClass}`}>
                  <Icon className="w-4 h-4" />
                </div>
              </div>
              <div className="flex items-center gap-4">
                <div className="relative w-20 h-20">
                  <svg className="w-20 h-20 -rotate-90" viewBox="0 0 80 80">
                    <circle
                      cx="40"
                      cy="40"
                      r={ringRadius}
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="6"
                      className="text-muted-foreground/40"
                    />
                    <circle
                      cx="40"
                      cy="40"
                      r={ringRadius}
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="6"
                      strokeLinecap="round"
                      strokeDasharray={ringCircumference}
                      strokeDashoffset={ringCircumference * (1 - percent / 100)}
                      className={ringClass}
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
                    <div className="text-lg font-semibold text-foreground leading-none">
                      {value}
                    </div>
                  </div>
                </div>
                <div>
                  <div className="text-xs uppercase tracking-wide text-muted-foreground">{unit}</div>
                  <div className="text-xs text-muted-foreground/70 mt-1">
                    {Math.round(percent)}% complete
                  </div>
                </div>
              </div>
            </div>
          ))}
        </motion.div>

        {/* Today's Macros */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">Today's Macros</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {[
              { label: "Protein", value: todayMacros?.protein || 0, target: profile?.targetProtein || 150, barClass: "bg-primary" },
              { label: "Carbs", value: todayMacros?.carbs || 0, target: profile?.targetCarbs || 200, barClass: "bg-nutrition" },
              { label: "Fat", value: todayMacros?.fat || 0, target: profile?.targetFat || 65, barClass: "bg-strength" },
            ].map((macro) => (
              <div key={macro.label}>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-muted-foreground">{macro.label}</span>
                  <span className="text-sm font-medium text-foreground">
                    {macro.value}g / {macro.target}g
                  </span>
                </div>
                <div className="h-2 bg-secondary rounded-full overflow-hidden">
                  <motion.div
                    className={`h-full ${macro.barClass} rounded-full`}
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(100, (macro.value / macro.target) * 100)}%` }}
                    transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: 0.15 }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Weekly Progress Chart */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">Weekly Calorie Intake</h2>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={weeklyData}>
              <defs>
                <linearGradient id="caloriesFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--color-primary)" stopOpacity={0.32} />
                  <stop offset="100%" stopColor="var(--color-primary)" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid key="grid" strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
              <XAxis key="xaxis" dataKey="day" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis key="yaxis" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} width={40} />
              <Tooltip
                key="tooltip"
                cursor={{ stroke: "var(--color-primary)", strokeWidth: 1, strokeDasharray: "4 4" }}
                contentStyle={{
                  backgroundColor: 'var(--color-popover)',
                  border: '1px solid var(--color-border)',
                  borderRadius: '12px',
                  boxShadow: '0 12px 32px -12px rgba(15,32,54,0.25)',
                  fontSize: 13,
                }}
              />
              <Area
                key="target-area"
                type="monotone"
                dataKey="target"
                stroke="var(--color-muted-foreground)"
                strokeWidth={1.5}
                strokeDasharray="5 5"
                fill="transparent"
                dot={false}
              />
              <Area
                key="calories-area"
                type="monotone"
                dataKey="calories"
                stroke="var(--color-primary)"
                strokeWidth={2.5}
                fill="url(#caloriesFill)"
                dot={{ fill: 'var(--color-primary)', r: 3.5, strokeWidth: 0 }}
                activeDot={{ r: 5.5, strokeWidth: 2, stroke: 'var(--color-card)' }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Quick Actions */}
        <motion.div variants={item} className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Link
            to="/tracker"
            className="p-6 surface-card surface-card-hover hover:border-nutrition/30 group"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <span className="w-11 h-11 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                  <Apple className="w-5 h-5" />
                </span>
                <div>
                  <h3 className="font-display font-medium text-foreground mb-0.5">Log a meal</h3>
                  <p className="text-sm text-muted-foreground">Track your nutrition</p>
                </div>
              </div>
              <ChevronRight className="w-5 h-5 text-muted-foreground/50 group-hover:text-nutrition group-hover:translate-x-0.5 transition-all" />
            </div>
          </Link>

          <Link
            to="/meal-planner"
            className="p-6 surface-card surface-card-hover hover:border-strength/30 group"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <span className="w-11 h-11 rounded-xl bg-strength-soft text-strength flex items-center justify-center">
                  <Sparkles className="w-5 h-5" />
                </span>
                <div>
                  <h3 className="font-display font-medium text-foreground mb-0.5">Plan your week</h3>
                  <p className="text-sm text-muted-foreground">Create meal schedules</p>
                </div>
              </div>
              <ChevronRight className="w-5 h-5 text-muted-foreground/50 group-hover:text-strength group-hover:translate-x-0.5 transition-all" />
            </div>
          </Link>
        </motion.div>
      </motion.div>
    </div>
  );
}
