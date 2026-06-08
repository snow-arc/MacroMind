import { useState, useEffect } from "react";
import { TrendingUp, TrendingDown, Minus, LineChart as LineChartIcon, Scale, Flame, Beef, Target } from "lucide-react";
import { AreaChart, Area, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from "recharts";
import { motion } from "motion/react";
import { getProfile, getWeightLogs, saveWeightLog } from "../utils/storage";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

const chartTooltipStyle = {
  backgroundColor: 'var(--color-popover)',
  border: '1px solid var(--color-border)',
  borderRadius: '12px',
  boxShadow: '0 12px 32px -12px rgba(15,32,54,0.25)',
  fontSize: 13,
};

interface ProgressEntry {
  date: string;
  weight: number;
  calories: number;
  protein: number;
}

export function Progress() {
  const [profile, setProfile] = useState<any>(null);
  const [progressData, setProgressData] = useState<ProgressEntry[]>([]);
  const [timeRange, setTimeRange] = useState<'week' | 'month' | 'all'>('month');
  const [weightLogDate, setWeightLogDate] = useState(() => new Date().toISOString().split('T')[0]);
  const [weightLogValue, setWeightLogValue] = useState<number>(0);

  useEffect(() => {
    const currentProfile = getProfile();
    setProfile(currentProfile);
    loadProgressData(currentProfile);
  }, []);

  const loadProgressData = (currentProfile: any) => {
    const keys = Object.keys(localStorage).filter((key) => key.startsWith('nutritrack_macros_'));
    const inBodyRaw = localStorage.getItem('nutritrack_inbody');
    const inBody = inBodyRaw ? JSON.parse(inBodyRaw) : null;
    const weightLogs = getWeightLogs();
    const fallbackWeight = currentProfile?.weight || 0;
    const weightMap = new Map(weightLogs.map((log) => [log.date, log.weight]));

    const macroDates = keys.map((key) => key.replace('nutritrack_macros_', ''));
    const dateSet = new Set([...macroDates, ...weightLogs.map((log) => log.date)]);
    const dates = Array.from(dateSet).sort((a, b) => a.localeCompare(b));

    const data: ProgressEntry[] = dates.map((date) => {
      const entryRaw = localStorage.getItem(`nutritrack_macros_${date}`);
      const entry = entryRaw ? JSON.parse(entryRaw) : null;
      const weight = weightMap.get(date)
        ?? (inBody?.date?.startsWith(date) ? inBody.weight : fallbackWeight);

      return {
        date,
        weight,
        calories: entry?.calories || 0,
        protein: entry?.protein || 0,
      } as ProgressEntry;
    });

    setProgressData(data);
  };

  const today = new Date();
  const rangeDays = timeRange === 'week' ? 7 : timeRange === 'month' ? 30 : 3650;
  const cutoff = new Date(today);
  cutoff.setDate(today.getDate() - rangeDays + 1);

  const filteredData = timeRange === 'all'
    ? progressData
    : progressData.filter((entry) => new Date(entry.date) >= cutoff);

  const weightChange = filteredData.length > 1
    ? filteredData[filteredData.length - 1].weight - filteredData[0].weight
    : 0;

  const avgCalories = filteredData.reduce((sum, d) => sum + d.calories, 0) / filteredData.length || 0;
  const avgProtein = filteredData.reduce((sum, d) => sum + d.protein, 0) / filteredData.length || 0;

  const weightChartData = filteredData.map(d => ({
    date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    weight: Math.round(d.weight * 10) / 10,
  }));

  const calorieChartData = filteredData.map(d => ({
    date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    calories: Math.round(d.calories),
    target: profile?.dailyCalories || 2000,
  }));

  const handleSaveWeight = () => {
    if (!weightLogDate || !weightLogValue) return;
    saveWeightLog({ date: weightLogDate, weight: weightLogValue });
    loadProgressData(profile);
  };

  const weightChangeColor = weightChange > 0 ? "text-strength" : weightChange < 0 ? "text-nutrition" : "text-muted-foreground";

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-6xl mx-auto space-y-6">
        <motion.div variants={item} className="flex items-center justify-between flex-wrap gap-4">
          <div className="flex items-center gap-3">
            <span className="w-11 h-11 rounded-2xl bg-strength-soft text-strength flex items-center justify-center">
              <LineChartIcon className="w-5 h-5" />
            </span>
            <div>
              <h1 className="text-2xl font-display font-semibold text-foreground">Progress Tracking</h1>
              <p className="text-muted-foreground mt-0.5">Monitor your journey over time</p>
            </div>
          </div>

          <div className="relative flex gap-1 surface-card p-1.5">
            {(['week', 'month', 'all'] as const).map(range => (
              <button
                key={range}
                onClick={() => setTimeRange(range)}
                className={`relative px-4 py-2 rounded-xl capitalize transition-colors duration-150 ${
                  timeRange === range ? 'text-primary-foreground' : 'text-foreground/65 hover:bg-secondary'
                }`}
              >
                {timeRange === range && (
                  <motion.span
                    layoutId="range-pill"
                    className="absolute inset-0 bg-primary rounded-xl shadow-[0_8px_18px_-8px_rgba(26,46,74,0.55)]"
                    transition={{ type: "spring", stiffness: 500, damping: 35 }}
                  />
                )}
                <span className="relative">{range}</span>
              </button>
            ))}
          </div>
        </motion.div>

        <motion.div variants={item} className="surface-card p-6">
          <div className="flex items-center justify-between gap-6 flex-wrap">
            <div className="flex items-center gap-3">
              <span className="w-9 h-9 rounded-xl bg-strength-soft text-strength flex items-center justify-center shrink-0">
                <Scale className="w-4 h-4" />
              </span>
              <div>
                <h2 className="font-display font-medium text-foreground">Log Weight</h2>
                <p className="text-sm text-muted-foreground mt-0.5">Add your current weight to track progress</p>
              </div>
            </div>
            <div className="flex items-end gap-3 flex-wrap">
              <div className="space-y-1">
                <label className="text-xs font-medium text-muted-foreground">Date</label>
                <input
                  type="date"
                  value={weightLogDate}
                  onChange={(event) => setWeightLogDate(event.target.value)}
                  className="px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium text-muted-foreground">Weight (kg)</label>
                <input
                  type="number"
                  min={1}
                  step="0.1"
                  value={weightLogValue || ''}
                  onChange={(event) => setWeightLogValue(Number(event.target.value))}
                  className="px-3 py-2 border border-input bg-input-background text-foreground rounded-xl focus:outline-none focus:ring-2 focus:ring-ring/25 focus:border-ring transition-colors"
                  placeholder="e.g. 72.4"
                />
              </div>
              <button
                onClick={handleSaveWeight}
                className="px-4 py-2 bg-strength text-strength-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 shadow-[0_10px_24px_-10px_rgba(230,81,0,0.5)]"
              >
                Save
              </button>
            </div>
          </div>
        </motion.div>

        {/* Key Metrics */}
        <motion.div variants={item} className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="surface-card surface-card-hover p-6">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm text-muted-foreground">Weight Change</span>
              <span className={`w-9 h-9 rounded-xl bg-secondary flex items-center justify-center ${weightChangeColor}`}>
                {weightChange > 0 ? (
                  <TrendingUp className="w-4 h-4" />
                ) : weightChange < 0 ? (
                  <TrendingDown className="w-4 h-4" />
                ) : (
                  <Minus className="w-4 h-4" />
                )}
              </span>
            </div>
            <div className={`text-3xl font-display font-semibold ${weightChangeColor}`}>
              {weightChange > 0 ? '+' : ''}{Math.abs(weightChange).toFixed(1)} kg
            </div>
            <div className="text-sm text-muted-foreground mt-1">
              {timeRange === 'week' ? 'This week' : timeRange === 'month' ? 'This month' : 'All time'}
            </div>
          </div>

          <div className="surface-card surface-card-hover p-6">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm text-muted-foreground">Avg Daily Calories</span>
              <span className="w-9 h-9 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                <Flame className="w-4 h-4" />
              </span>
            </div>
            <div className="text-3xl font-display font-semibold text-foreground">{Math.round(avgCalories)}</div>
            <div className="text-sm text-muted-foreground mt-1">
              Target: {profile?.dailyCalories || 2000} cal
            </div>
          </div>

          <div className="surface-card surface-card-hover p-6">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm text-muted-foreground">Avg Daily Protein</span>
              <span className="w-9 h-9 rounded-xl bg-secondary text-primary flex items-center justify-center">
                <Beef className="w-4 h-4" />
              </span>
            </div>
            <div className="text-3xl font-display font-semibold text-foreground">{Math.round(avgProtein)}g</div>
            <div className="text-sm text-muted-foreground mt-1">
              Target: {profile?.targetProtein || 150}g
            </div>
          </div>
        </motion.div>

        {/* Weight Progress Chart */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">Weight Progress</h2>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={weightChartData}>
              <defs>
                <linearGradient id="weightFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--color-strength)" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="var(--color-strength)" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid key="grid" strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
              <XAxis key="xaxis" dataKey="date" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis key="yaxis" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} domain={['dataMin - 1', 'dataMax + 1']} width={40} />
              <Tooltip key="tooltip" cursor={{ stroke: "var(--color-strength)", strokeWidth: 1, strokeDasharray: "4 4" }} contentStyle={chartTooltipStyle} />
              <Area
                key="weight-area"
                type="monotone"
                dataKey="weight"
                stroke="var(--color-strength)"
                strokeWidth={2.5}
                fill="url(#weightFill)"
                dot={{ fill: 'var(--color-strength)', r: 3.5, strokeWidth: 0 }}
                activeDot={{ r: 5.5, strokeWidth: 2, stroke: 'var(--color-card)' }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Calorie Intake Chart */}
        <motion.div variants={item} className="surface-card p-6">
          <h2 className="font-display font-medium text-foreground mb-4">Calorie Intake</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={calorieChartData}>
              <CartesianGrid key="grid" strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
              <XAxis key="xaxis" dataKey="date" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis key="yaxis" stroke="var(--color-muted-foreground)" fontSize={12} tickLine={false} axisLine={false} width={40} />
              <Tooltip key="tooltip" cursor={{ fill: "var(--color-secondary)" }} contentStyle={chartTooltipStyle} />
              <Bar key="calories-bar" dataKey="calories" fill="var(--color-nutrition)" radius={[6, 6, 0, 0]} maxBarSize={36} />
              <Line
                key="target-line"
                type="monotone"
                dataKey="target"
                stroke="var(--color-muted-foreground)"
                strokeWidth={1.5}
                strokeDasharray="5 5"
                dot={false}
              />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Goal Status */}
        {profile && (
          <motion.div variants={item} className="surface-card p-6">
            <h2 className="font-display font-medium text-foreground mb-4">Goal Status</h2>
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div className="flex items-center gap-3">
                <span className="w-9 h-9 rounded-xl bg-strength-soft text-strength flex items-center justify-center">
                  <Target className="w-4 h-4" />
                </span>
                <div>
                  <div className="font-medium text-foreground">
                    {profile.goal === 'weight_loss' ? 'Weight Loss' : profile.goal === 'weight_gain' ? 'Weight Gain' : profile.goal === 'muscle_gain' ? 'Muscle Gain' : 'Maintenance'}
                  </div>
                  <div className="text-sm text-muted-foreground">Current goal</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-display font-semibold text-lg text-foreground">
                  {filteredData.length > 0
                    ? `${filteredData[filteredData.length - 1].weight.toFixed(1)} kg`
                    : 'N/A'}
                </div>
                <div className="text-sm text-muted-foreground">Current weight</div>
              </div>
            </div>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
