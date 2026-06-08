import { useEffect, useMemo, useState } from "react";
import { Activity, TrendingUp, TrendingDown, Minus, Dumbbell, Gauge, Scale, Sparkles, Award } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { motion } from "motion/react";
import { getProfile } from "../utils/storage";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

interface StrengthLog {
  id: string;
  date: string;
  exercise: string;
  weight: number;
  reps: number;
  sets: number;
}

interface InBodyData {
  date: string;
  weight: number;
  bodyFat: number;
  muscleMass: number;
  bmr: number;
  fileName: string;
}

const STORAGE_KEY = "nutritrack_strength_logs";
const EXERCISE_GROUPS: Record<string, "upper" | "lower" | "full"> = {
  "Bench Press": "upper",
  "Shoulder Press": "upper",
  "Pull-Up": "upper",
  "Barbell Row": "upper",
  "Squat": "lower",
  "Deadlift": "lower",
  "Leg Press": "lower",
  "Hip Thrust": "lower",
  "Clean": "full",
};

const defaultLogs: StrengthLog[] = [
  { id: "1", date: "2026-05-10", exercise: "Bench Press", weight: 60, reps: 8, sets: 4 },
  { id: "2", date: "2026-05-17", exercise: "Bench Press", weight: 65, reps: 8, sets: 4 },
  { id: "3", date: "2026-05-24", exercise: "Bench Press", weight: 70, reps: 8, sets: 4 },
  { id: "4", date: "2026-05-10", exercise: "Squat", weight: 90, reps: 6, sets: 4 },
  { id: "5", date: "2026-05-17", exercise: "Squat", weight: 95, reps: 6, sets: 4 },
  { id: "6", date: "2026-05-24", exercise: "Squat", weight: 102.5, reps: 5, sets: 4 },
  { id: "7", date: "2026-05-10", exercise: "Deadlift", weight: 110, reps: 5, sets: 3 },
  { id: "8", date: "2026-05-17", exercise: "Deadlift", weight: 120, reps: 5, sets: 3 },
  { id: "9", date: "2026-05-24", exercise: "Deadlift", weight: 125, reps: 4, sets: 3 },
];

const workouts = Object.keys(EXERCISE_GROUPS);

const calculateOneRm = (weight: number, reps: number) => {
  return Math.round(weight * (1 + 0.0333 * reps));
};

const formatDate = (value: string) => {
  const date = new Date(value);
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
};

const getStrengthLevel = (ratio: number) => {
  if (ratio >= 1.6) return "Advanced";
  if (ratio >= 1.25) return "Intermediate";
  if (ratio >= 1.0) return "Novice";
  return "Beginner";
};

const calculateTrend = (values: number[]) => {
  if (values.length < 2) return 0;
  const first = values[0];
  const last = values[values.length - 1];
  if (first === 0) return 0;
  return ((last - first) / first) * 100;
};

export function StrengthMonitoring() {
  const [profile, setProfile] = useState<any>(null);
  const [logs, setLogs] = useState<StrengthLog[]>([]);
  const [selectedExercise, setSelectedExercise] = useState(workouts[0]);
  const [newLog, setNewLog] = useState({
    date: new Date().toISOString().split("T")[0],
    exercise: workouts[0],
    weight: 60,
    reps: 8,
    sets: 4,
  });

  const inBody: InBodyData | null = useMemo(() => {
    const stored = localStorage.getItem("nutritrack_inbody");
    return stored ? JSON.parse(stored) : null;
  }, []);

  useEffect(() => {
    setProfile(getProfile());
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      setLogs(JSON.parse(stored));
    } else {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(defaultLogs));
      setLogs(defaultLogs);
    }
  }, []);

  const saveLogs = (next: StrengthLog[]) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    setLogs(next);
  };

  const handleAddLog = () => {
    const entry: StrengthLog = {
      id: Date.now().toString(),
      date: newLog.date,
      exercise: newLog.exercise,
      weight: Number(newLog.weight),
      reps: Number(newLog.reps),
      sets: Number(newLog.sets),
    };
    saveLogs([...logs, entry]);
  };

  const exercises = useMemo(() => {
    const unique = Array.from(new Set(logs.map(log => log.exercise)));
    return unique.length ? unique : workouts;
  }, [logs]);

  const selectedLogs = useMemo(() => {
    return logs
      .filter(log => log.exercise === selectedExercise)
      .sort((a, b) => a.date.localeCompare(b.date));
  }, [logs, selectedExercise]);

  const oneRmSeries = useMemo(() => {
    return selectedLogs.map(log => ({
      date: formatDate(log.date),
      oneRm: calculateOneRm(log.weight, log.reps),
    }));
  }, [selectedLogs]);

  const latestOneRm = oneRmSeries.length ? oneRmSeries[oneRmSeries.length - 1].oneRm : 0;
  const trendPercent = calculateTrend(oneRmSeries.map(item => item.oneRm));
  const bodyWeight = inBody?.weight || profile?.weight || 70;
  const leanMass = inBody?.muscleMass || bodyWeight * 0.4;
  const strengthToWeight = bodyWeight ? latestOneRm / bodyWeight : 0;
  const strengthToMuscle = leanMass ? latestOneRm / leanMass : 0;

  const level = getStrengthLevel(strengthToWeight);

  const upperValues = logs
    .filter(log => EXERCISE_GROUPS[log.exercise] === "upper")
    .map(log => calculateOneRm(log.weight, log.reps));
  const lowerValues = logs
    .filter(log => EXERCISE_GROUPS[log.exercise] === "lower")
    .map(log => calculateOneRm(log.weight, log.reps));
  const avgUpper = upperValues.reduce((sum, val) => sum + val, 0) / (upperValues.length || 1);
  const avgLower = lowerValues.reduce((sum, val) => sum + val, 0) / (lowerValues.length || 1);

  const imbalanceNote = avgUpper && avgLower
    ? avgUpper / avgLower < 0.65
      ? "Your upper body strength is lagging. Add pull-ups and rows twice per week."
      : avgLower / avgUpper < 0.65
        ? "Your lower body strength is lagging. Add squats or split squats twice per week."
        : "Upper and lower body strength are balanced."
    : "Add more logs to detect muscle group imbalances.";

  const recommendations = [
    "Increase protein intake to support muscle growth.",
    "Focus on progressive overload in your main lifts.",
    imbalanceNote,
  ];

  const trendColorClass = trendPercent > 0 ? "text-nutrition" : trendPercent < 0 ? "text-destructive" : "text-muted-foreground";

  const metricCards = [
    {
      label: "Current 1RM",
      value: `${latestOneRm} kg`,
      sub: `${trendPercent >= 0 ? "+" : ""}${trendPercent.toFixed(1)}% vs first log`,
      icon: trendPercent > 0 ? TrendingUp : trendPercent < 0 ? TrendingDown : Minus,
      accent: trendColorClass,
      chip: "bg-secondary",
    },
    {
      label: "Strength Level",
      value: level,
      sub: `ratio ${strengthToWeight.toFixed(2)}× bodyweight`,
      icon: Award,
      accent: "text-strength",
      chip: "bg-strength-soft",
    },
    {
      label: "Strength / Weight",
      value: `${strengthToWeight.toFixed(2)}×`,
      sub: `based on ${bodyWeight} kg`,
      icon: Scale,
      accent: "text-primary",
      chip: "bg-secondary",
    },
    {
      label: "Strength / Muscle",
      value: `${strengthToMuscle.toFixed(2)}×`,
      sub: `lean mass ${leanMass.toFixed(1)} kg`,
      icon: Gauge,
      accent: "text-[#5b8def]",
      chip: "bg-secondary",
    },
  ];

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-6xl mx-auto space-y-6">
        {/* Header banner — flagship feature treatment */}
        <motion.div
          variants={item}
          className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-strength via-[#d9480f] to-navy-deep text-white p-7 shadow-[0_24px_60px_-24px_rgba(230,81,0,0.5)]"
        >
          <div className="absolute -right-10 -top-16 w-56 h-56 rounded-full bg-white/10 blur-2xl" />
          <div className="absolute right-16 bottom-0 w-40 h-40 rounded-full bg-[#1fb3a3]/20 blur-2xl" />
          <div className="relative flex items-center justify-between flex-wrap gap-4">
            <div className="flex items-center gap-4">
              <span className="w-12 h-12 rounded-2xl bg-white/15 backdrop-blur-sm flex items-center justify-center">
                <Dumbbell className="w-6 h-6" />
              </span>
              <div>
                <div className="flex items-center gap-2 text-xs uppercase tracking-[0.16em] text-white/70 mb-1">
                  <Sparkles className="w-3.5 h-3.5" />
                  Flagship feature
                </div>
                <h1 className="text-2xl font-display font-semibold">Strength Monitoring</h1>
                <p className="text-white/75 mt-1">Track performance progress beyond weight changes</p>
              </div>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-white/10 backdrop-blur-sm text-sm">
              <Activity className="w-4 h-4" />
              <span>Currently viewing — {selectedExercise}</span>
            </div>
          </div>
        </motion.div>

        <motion.div variants={item} className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {metricCards.map(({ label, value, sub, icon: Icon, accent, chip }) => (
            <div key={label} className="surface-card surface-card-hover p-6">
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm text-muted-foreground">{label}</span>
                <span className={`w-9 h-9 rounded-xl ${chip} ${accent} flex items-center justify-center`}>
                  <Icon className="w-4 h-4" />
                </span>
              </div>
              <div className={`text-3xl font-display font-semibold ${accent}`}>
                {value}
              </div>
              <div className="text-sm text-muted-foreground mt-1">{sub}</div>
            </div>
          ))}
        </motion.div>

        <motion.div variants={item} className="surface-card p-6 space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-3">
            <h2 className="font-display font-medium text-foreground">Strength Trend — Estimated 1RM</h2>
            <select
              value={selectedExercise}
              onChange={(event) => setSelectedExercise(event.target.value)}
              className="px-3 py-2 text-sm border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
            >
              {exercises.map(exercise => (
                <option key={exercise} value={exercise}>{exercise}</option>
              ))}
            </select>
          </div>
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={oneRmSeries}>
              <defs>
                <linearGradient id="oneRmFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--color-strength)" stopOpacity={0.32} />
                  <stop offset="100%" stopColor="var(--color-strength)" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid key="grid" strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
              <XAxis key="xaxis" dataKey="date" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis key="yaxis" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} width={40} />
              <Tooltip
                key="tooltip"
                cursor={{ stroke: "var(--color-strength)", strokeWidth: 1, strokeDasharray: "4 4" }}
                contentStyle={{
                  backgroundColor: "var(--color-popover)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "12px",
                  boxShadow: "0 12px 32px -12px rgba(15,32,54,0.25)",
                  fontSize: 13,
                }}
              />
              <Area
                key="one-rm-area"
                type="monotone"
                dataKey="oneRm"
                stroke="var(--color-strength)"
                strokeWidth={2.5}
                fill="url(#oneRmFill)"
                dot={{ fill: "var(--color-strength)", r: 3.5, strokeWidth: 0 }}
                activeDot={{ r: 5.5, strokeWidth: 2, stroke: "var(--color-card)" }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </motion.div>

        <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="surface-card p-6">
            <h3 className="font-display font-medium text-foreground mb-4">Log a Workout</h3>
            <div className="space-y-3 text-sm">
              <div className="space-y-1">
                <label className="text-xs font-medium text-muted-foreground">Workout date</label>
                <input
                  type="date"
                  value={newLog.date}
                  onChange={(event) => setNewLog({ ...newLog, date: event.target.value })}
                  className="w-full px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-muted-foreground">Exercise</label>
                <select
                  value={newLog.exercise}
                  onChange={(event) => setNewLog({ ...newLog, exercise: event.target.value })}
                  className="w-full px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                >
                  {workouts.map(exercise => (
                    <option key={exercise} value={exercise}>{exercise}</option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-3 gap-2">
                <div className="space-y-1">
                  <label className="text-xs font-medium text-muted-foreground">Weight (kg)</label>
                  <input
                    type="number"
                    min={1}
                    value={newLog.weight}
                    onChange={(event) => setNewLog({ ...newLog, weight: Number(event.target.value) })}
                    className="w-full px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    placeholder="e.g. 80"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium text-muted-foreground">Reps</label>
                  <input
                    type="number"
                    min={1}
                    value={newLog.reps}
                    onChange={(event) => setNewLog({ ...newLog, reps: Number(event.target.value) })}
                    className="w-full px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    placeholder="e.g. 8"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium text-muted-foreground">Sets</label>
                  <input
                    type="number"
                    min={1}
                    value={newLog.sets}
                    onChange={(event) => setNewLog({ ...newLog, sets: Number(event.target.value) })}
                    className="w-full px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                    placeholder="e.g. 4"
                  />
                </div>
              </div>
              <button
                onClick={handleAddLog}
                className="w-full px-4 py-2.5 bg-strength text-strength-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 shadow-[0_10px_24px_-10px_rgba(230,81,0,0.5)]"
              >
                Save Workout
              </button>
            </div>
          </div>

          <div className="surface-card p-6">
            <div className="flex items-center gap-2.5 mb-4">
              <span className="w-9 h-9 rounded-xl bg-strength-soft text-strength flex items-center justify-center">
                <Activity className="w-4 h-4" />
              </span>
              <h3 className="font-display font-medium text-foreground">Personalized Guidance</h3>
            </div>
            <ul className="space-y-3 text-sm text-foreground/75">
              {recommendations.map((rec, index) => (
                <li key={index} className="flex items-start gap-2.5">
                  <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-strength shrink-0" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="surface-card p-6">
            <h3 className="font-display font-medium text-foreground mb-4">Reminders</h3>
            <div className="space-y-3 text-sm">
              <div className="flex items-start justify-between gap-3 p-3 rounded-xl bg-secondary/60">
                <span className="text-foreground/80">Time to log today's workout.</span>
                <span className="text-xs text-muted-foreground shrink-0">Today</span>
              </div>
              <div className="flex items-start justify-between gap-3 p-3 rounded-xl bg-nutrition-soft/60">
                <span className="text-foreground/80">You've improved {selectedExercise} by {Math.abs(trendPercent).toFixed(1)}% this month.</span>
                <span className="text-xs text-muted-foreground shrink-0">Month</span>
              </div>
              <div className="flex items-start justify-between gap-3 p-3 rounded-xl bg-secondary/60">
                <span className="text-foreground/80">Review recovery and sleep quality after heavy sessions.</span>
                <span className="text-xs text-muted-foreground shrink-0">Weekly</span>
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}
