import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import apiService from '../services/api';
import { useToast } from '../hooks/useToast';
import {
  Shield, AlertTriangle, CheckCircle, BarChart3, Mail, Globe,
  Eye, Activity, ArrowRight, ShieldCheck, Zap, Clock, Target, RefreshCw,
  ChevronRight, ScanSearch, FileText, Settings, ArrowUpRight, ArrowDownRight,
  Loader2, AlertCircle, ExternalLink, Trash2
} from 'lucide-react';

// ─────────────────────────────────────────────────
//  CHART COMPONENTS (pure SVG — zero dependencies)
// ─────────────────────────────────────────────────

// Mini sparkline bar chart for daily scans
function DailyBarChart({ data }) {
  if (!data || data.length === 0) return null;
  const maxVal = Math.max(...data.map(d => d.total), 1);
  const barWidth = 28;
  const gap = 6;
  const chartHeight = 120;
  const chartWidth = data.length * (barWidth + gap) - gap;
  const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

  return (
    <svg viewBox={`0 0 ${chartWidth + 20} ${chartHeight + 30}`} className="w-full h-full" preserveAspectRatio="xMidYMid meet">
      {data.map((d, i) => {
        const barHeight = maxVal > 0 ? (d.total / maxVal) * (chartHeight - 10) : 0;
        const threatHeight = maxVal > 0 ? (d.threats / maxVal) * (chartHeight - 10) : 0;
        const x = i * (barWidth + gap) + 10;
        const y = chartHeight - barHeight;
        const dayIndex = new Date(Date.now() - d.daysAgo * 86400000).getDay();

        return (
          <g key={i}>
            {/* Safe portion (bottom) */}
            <rect
              x={x} y={y} width={barWidth} height={barHeight}
              rx={4} fill="rgba(59,130,246,0.25)" stroke="rgba(59,130,246,0.3)" strokeWidth="0.5"
              className="transition-all duration-500"
            />
            {/* Threat portion (top overlay) */}
            {threatHeight > 0 && (
              <rect
                x={x} y={chartHeight - threatHeight} width={barWidth} height={threatHeight}
                rx={4} fill="rgba(239,68,68,0.4)" stroke="rgba(239,68,68,0.4)" strokeWidth="0.5"
              />
            )}
            {/* Value label */}
            {d.total > 0 && (
              <text x={x + barWidth / 2} y={y - 4} textAnchor="middle" fill="#94a3b8" fontSize="9" fontWeight="600">
                {d.total}
              </text>
            )}
            {/* Day label */}
            <text x={x + barWidth / 2} y={chartHeight + 16} textAnchor="middle" fill="#52525b" fontSize="9" fontWeight="500">
              {days[dayIndex]}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

// Donut/ring chart for safe vs threat ratio
function DonutChart({ safe, threat, size = 140 }) {
  const total = safe + threat;
  const safePercent = total > 0 ? (safe / total) * 100 : 100;
  const radius = (size - 16) / 2;
  const center = size / 2;
  const strokeWidth = 14;
  const circumference = 2 * Math.PI * radius;
  const safeArc = (safePercent / 100) * circumference;

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg viewBox={`0 0 ${size} ${size}`} className="transform -rotate-90">
        {/* Background ring */}
        <circle cx={center} cy={center} r={radius} fill="none" stroke="rgba(239,68,68,0.2)" strokeWidth={strokeWidth} />
        {/* Safe arc */}
        <circle
          cx={center} cy={center} r={radius} fill="none"
          stroke="rgba(34,197,94,0.6)" strokeWidth={strokeWidth}
          strokeDasharray={`${safeArc} ${circumference}`}
          strokeLinecap="round"
          className="transition-all duration-1000"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-2xl font-black text-white">{safePercent.toFixed(0)}%</span>
        <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-wider">Safe</span>
      </div>
    </div>
  );
}

// Horizontal progress/gauge bar
function GaugeBar({ value, max = 100, color = 'blue', label }) {
  const pct = max > 0 ? Math.min((value / max) * 100, 100) : 0;
  const colors = {
    blue: 'from-blue-500 to-blue-400',
    green: 'from-emerald-500 to-emerald-400',
    red: 'from-red-500 to-red-400',
    indigo: 'from-indigo-500 to-indigo-400',
    amber: 'from-amber-500 to-amber-400',
  };
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-xs">
        <span className="font-semibold text-zinc-400">{label}</span>
        <span className="font-bold text-zinc-300">{value}</span>
      </div>
      <div className="h-2 bg-zinc-800 rounded-full overflow-hidden">
        <motion.div
          className={`h-full rounded-full bg-gradient-to-r ${colors[color]}`}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
        />
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────
//  STAT CARD
// ─────────────────────────────────────────────────
function StatCard({ title, value, icon: Icon, color, subtitle, trend }) {
  const colorStyles = {
    blue: { bg: 'bg-blue-500/10', border: 'border-blue-500/15', text: 'text-blue-400', glow: 'shadow-blue-500/5' },
    red: { bg: 'bg-red-500/10', border: 'border-red-500/15', text: 'text-red-400', glow: 'shadow-red-500/5' },
    green: { bg: 'bg-emerald-500/10', border: 'border-emerald-500/15', text: 'text-emerald-400', glow: 'shadow-emerald-500/5' },
    indigo: { bg: 'bg-indigo-500/10', border: 'border-indigo-500/15', text: 'text-indigo-400', glow: 'shadow-indigo-500/5' },
    amber: { bg: 'bg-amber-500/10', border: 'border-amber-500/15', text: 'text-amber-400', glow: 'shadow-amber-500/5' },
  };
  const c = colorStyles[color] || colorStyles.blue;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className={`bg-zinc-900/70 backdrop-blur-sm p-5 rounded-2xl border border-zinc-800/60 hover:border-zinc-700/60 shadow-lg ${c.glow} transition-all duration-300 hover:-translate-y-0.5`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className={`p-2.5 rounded-xl ${c.bg} border ${c.border}`}>
          <Icon className={`w-5 h-5 ${c.text}`} />
        </div>
        {trend && (
          <span className={`flex items-center gap-0.5 text-xs font-bold ${trend >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
            {trend >= 0 ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
            {Math.abs(trend)}%
          </span>
        )}
      </div>
      <p className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-1">{title}</p>
      <p className="text-2xl font-black text-white">{value}</p>
      {subtitle && <p className="text-[11px] text-zinc-500 mt-1">{subtitle}</p>}
    </motion.div>
  );
}

// ─────────────────────────────────────────────────
//  MAIN DASHBOARD
// ─────────────────────────────────────────────────
export default function Dashboard() {
  const { toast } = useToast();
  const [user] = useState(() => {
    const u = apiService.getUser();
    return {
      name: u?.name || localStorage.getItem('userName') || localStorage.getItem('userEmail')?.split('@')[0] || 'User',
      email: u?.email || localStorage.getItem('userEmail') || 'user@example.com'
    };
  });

  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);

  const fetchDashboardData = async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError(null);

      const data = await apiService.getStats();
      setStats(data);
      setLastUpdate(new Date());
      if (isRefresh) toast.success('Dashboard data updated');
    } catch (err) {
      console.error('Dashboard fetch error:', err);
      setError(err.message || 'Failed to load dashboard data');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleReset = async () => {
    if (window.confirm('Are you sure you want to delete ALL scan history? This action cannot be undone.')) {
      try {
        setRefreshing(true);
        await apiService.deleteScanHistory();
        toast.success('System reset complete. All data cleared.');
        fetchDashboardData(); // Refresh to show empty state
      } catch (error) {
        toast.error('Failed to reset system: ' + error.message);
      } finally {
        setRefreshing(false);
      }
    }
  };

  useEffect(() => {
    fetchDashboardData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(() => fetchDashboardData(true), 30000);
    return () => clearInterval(interval);
  }, []);

  // Derived values
  const recentScans = stats?.recentScans || [];
  const dailyScans = stats?.dailyScans || [];
  const typeBreakdown = stats?.typeBreakdown || {};
  const urlScans = typeBreakdown.url || 0;
  const emailScans = typeBreakdown.email || 0;
  const totalScans = stats?.totalScans || 0;
  const threatsDetected = stats?.threatsDetected || 0;
  const safeScans = stats?.safeScans || 0;
  const accuracy = stats?.accuracy || 0;
  const threatRate = stats?.threatRate || 0;
  const avgConfidence = stats?.avgConfidence || 0;

  // Greeting text
  const getGreeting = () => {
    const h = new Date().getHours();
    if (h < 12) return 'Good morning';
    if (h < 17) return 'Good afternoon';
    return 'Good evening';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 text-blue-500 animate-spin mx-auto mb-3" />
          <p className="text-zinc-500 text-sm font-medium">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-950 pt-6 pb-16 font-sans">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">

        {/* ─── HEADER ─── */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-col lg:flex-row lg:items-center justify-between gap-5"
        >
          <div>
            <h1 className="text-2xl font-black text-white tracking-tight">
              {getGreeting()}, <span className="text-blue-400">{user.name}</span>
            </h1>
            <p className="text-sm text-zinc-500 mt-1 flex items-center gap-2">
              <span className="flex items-center gap-1.5">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
                </span>
                System Protected
              </span>
              {lastUpdate && (
                <span className="text-zinc-600">• Updated {lastUpdate.toLocaleTimeString()}</span>
              )}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={handleReset}
              disabled={refreshing}
              className="p-2.5 rounded-xl border border-red-900/30 text-red-400 hover:bg-red-900/20 hover:text-red-300 transition-all disabled:opacity-50"
              title="Reset All Data"
            >
              <Trash2 className="w-4 h-4" />
            </button>
            <button
              onClick={() => fetchDashboardData(true)}
              disabled={refreshing}
              className="px-4 py-2.5 rounded-xl border border-zinc-800 text-zinc-400 hover:text-white hover:bg-zinc-800/60 hover:border-zinc-700 transition-all text-sm font-semibold flex items-center gap-2 disabled:opacity-50"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            <Link to="/scan">
              <button className="px-5 py-2.5 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold text-sm shadow-lg shadow-blue-600/15 hover:shadow-blue-500/25 hover:-translate-y-0.5 transition-all flex items-center gap-2">
                <ScanSearch className="w-4 h-4" /> New Scan
              </button>
            </Link>
          </div>
        </motion.div>

        {/* ─── ERROR BANNER ─── */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 flex items-center gap-3"
            >
              <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0" />
              <p className="text-sm text-red-300">{error}</p>
              <button onClick={() => fetchDashboardData()} className="ml-auto text-red-400 hover:text-red-300 text-xs font-bold uppercase">Retry</button>
            </motion.div>
          )}
        </AnimatePresence>

        {/* ─── STAT CARDS ─── */}
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <StatCard title="Total Scans" value={totalScans} icon={BarChart3} color="blue" subtitle="All time" />
          <StatCard title="Threats Found" value={threatsDetected} icon={AlertTriangle} color="red" subtitle={`${threatRate}% threat rate`} />
          <StatCard title="Safe Scans" value={safeScans} icon={CheckCircle} color="green" />
          <StatCard title="AI Accuracy" value={`${accuracy}%`} icon={ShieldCheck} color="indigo" />
          <StatCard title="Avg. Confidence" value={`${avgConfidence}%`} icon={Target} color="amber" />
        </div>

        {/* ─── MAIN GRID ─── */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

          {/* ── Daily Activity Chart (2 cols) ── */}
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 }}
            className="lg:col-span-2 bg-zinc-900/70 backdrop-blur-sm rounded-2xl border border-zinc-800/60 shadow-lg overflow-hidden"
          >
            <div className="px-6 py-4 border-b border-zinc-800/60 flex items-center justify-between">
              <div>
                <h2 className="font-bold text-white flex items-center gap-2">
                  <Activity className="w-4 h-4 text-zinc-500" /> Activity — Last 7 Days
                </h2>
                <p className="text-xs text-zinc-500 mt-0.5">Scans performed daily</p>
              </div>
              <div className="flex items-center gap-4 text-xs font-semibold">
                <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-sm bg-blue-500/40" /> Scans</span>
                <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-sm bg-red-500/50" /> Threats</span>
              </div>
            </div>
            <div className="p-6">
              {dailyScans.some(d => d.total > 0) ? (
                <div className="h-[160px]">
                  <DailyBarChart data={dailyScans} />
                </div>
              ) : (
                <div className="h-[160px] flex flex-col items-center justify-center">
                  <BarChart3 className="w-8 h-8 text-zinc-700 mb-2" />
                  <p className="text-sm text-zinc-600 font-medium">No activity this week</p>
                  <Link to="/scan" className="text-xs text-blue-400 hover:text-blue-300 mt-1 font-semibold">Run your first scan →</Link>
                </div>
              )}
            </div>
          </motion.div>

          {/* ── Safety Score Ring ── */}
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-zinc-900/70 backdrop-blur-sm rounded-2xl border border-zinc-800/60 shadow-lg p-6"
          >
            <h2 className="font-bold text-white flex items-center gap-2 mb-1">
              <Shield className="w-4 h-4 text-zinc-500" /> Safety Score
            </h2>
            <p className="text-xs text-zinc-500 mb-5">Threat vs safe ratio</p>
            <div className="flex justify-center mb-5">
              <DonutChart safe={safeScans} threat={threatsDetected} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-emerald-500/8 border border-emerald-500/10 rounded-xl p-3 text-center">
                <p className="text-lg font-black text-emerald-400">{safeScans}</p>
                <p className="text-[10px] font-bold text-zinc-500 uppercase">Safe</p>
              </div>
              <div className="bg-red-500/8 border border-red-500/10 rounded-xl p-3 text-center">
                <p className="text-lg font-black text-red-400">{threatsDetected}</p>
                <p className="text-[10px] font-bold text-zinc-500 uppercase">Threats</p>
              </div>
            </div>
          </motion.div>
        </div>

        {/* ─── SECOND ROW ─── */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

          {/* ── Recent Scans (2 cols) ── */}
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.25 }}
            className="lg:col-span-2 bg-zinc-900/70 backdrop-blur-sm rounded-2xl border border-zinc-800/60 shadow-lg overflow-hidden"
          >
            <div className="px-6 py-4 border-b border-zinc-800/60 flex items-center justify-between">
              <h2 className="font-bold text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-zinc-500" /> Recent Scans
              </h2>
              <Link to="/report" className="text-xs font-bold text-blue-400 hover:text-blue-300 flex items-center gap-1 transition-colors">
                View All <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            {recentScans.length > 0 ? (
              <div className="divide-y divide-zinc-800/40">
                {recentScans.map((scan, index) => (
                  <motion.div
                    key={scan.id || index}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.3 + index * 0.05 }}
                    className="px-6 py-3.5 hover:bg-zinc-800/30 transition-colors flex items-center justify-between group"
                  >
                    <div className="flex items-center gap-3 min-w-0">
                      <div className={`p-2 rounded-lg flex-shrink-0 ${scan.type === 'Email'
                        ? 'bg-indigo-500/10 text-indigo-400'
                        : 'bg-blue-500/10 text-blue-400'
                        }`}>
                        {scan.type === 'Email' ? <Mail className="w-4 h-4" /> : <Globe className="w-4 h-4" />}
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-semibold text-zinc-200 truncate max-w-[280px]">{scan.target}</p>
                        <p className="text-[11px] text-zinc-600 font-mono mt-0.5">
                          {new Date(scan.timestamp).toLocaleDateString()} • {new Date(scan.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={`px-2.5 py-1 rounded-lg text-[11px] font-bold ${!scan.isSafe
                        ? 'bg-red-500/10 text-red-400 border border-red-500/15'
                        : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/15'
                        }`}>
                        {!scan.isSafe ? 'THREAT' : 'SAFE'}
                      </span>
                      <span className="text-xs font-mono font-bold text-zinc-400 w-14 text-right hidden sm:block">
                        {(scan.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  </motion.div>
                ))}
              </div>
            ) : (
              <div className="p-12 text-center">
                <div className="w-14 h-14 bg-zinc-800/80 rounded-2xl flex items-center justify-center mx-auto mb-3">
                  <Activity className="w-7 h-7 text-zinc-600" />
                </div>
                <h3 className="text-white font-bold text-sm">No scans yet</h3>
                <p className="text-zinc-500 text-xs mt-1 mb-4">Start analyzing URLs and emails to see results here</p>
                <Link to="/scan">
                  <button className="px-4 py-2 bg-blue-500/10 text-blue-400 border border-blue-500/15 rounded-lg text-xs font-bold hover:bg-blue-500/15 transition-colors">
                    Run First Scan
                  </button>
                </Link>
              </div>
            )}
          </motion.div>

          {/* ── Scan Type Breakdown + Quick Actions ── */}
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="space-y-5"
          >
            {/* Type Breakdown */}
            <div className="bg-zinc-900/70 backdrop-blur-sm rounded-2xl border border-zinc-800/60 shadow-lg p-5">
              <h2 className="font-bold text-white text-sm flex items-center gap-2 mb-4">
                <Target className="w-4 h-4 text-zinc-500" /> Scan Breakdown
              </h2>
              <div className="space-y-3">
                <GaugeBar
                  label="URL Scans"
                  value={urlScans}
                  max={Math.max(totalScans, 1)}
                  color="blue"
                />
                <GaugeBar
                  label="Email Scans"
                  value={emailScans}
                  max={Math.max(totalScans, 1)}
                  color="indigo"
                />
                <GaugeBar
                  label="Threats Caught"
                  value={threatsDetected}
                  max={Math.max(totalScans, 1)}
                  color="red"
                />
              </div>
            </div>

            {/* Threat Intel Card */}
            <div className="bg-gradient-to-br from-indigo-500/10 to-blue-500/5 rounded-2xl border border-indigo-500/10 p-5 relative overflow-hidden">
              <div className="absolute top-0 right-0 p-3 opacity-5">
                <Shield className="w-24 h-24" />
              </div>
              <div className="relative z-10">
                <div className="w-9 h-9 bg-indigo-500/10 rounded-lg flex items-center justify-center mb-3 border border-indigo-500/10">
                  <Eye className="w-4 h-4 text-indigo-400" />
                </div>
                <h3 className="text-sm font-bold text-white mb-1.5">Threat Intelligence</h3>
                <p className="text-xs text-zinc-400 leading-relaxed mb-3">
                  Homograph attacks using look-alike Unicode characters are trending. Always verify domain names character by character.
                </p>
                <a href="https://en.wikipedia.org/wiki/IDN_homograph_attack" target="_blank" rel="noopener" className="text-[11px] font-bold text-indigo-400 hover:text-indigo-300 flex items-center gap-1 transition-colors">
                  Learn More <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>

            {/* Quick Actions */}
            <div className="bg-zinc-900/70 backdrop-blur-sm rounded-2xl border border-zinc-800/60 shadow-lg p-5">
              <h2 className="font-bold text-white text-sm flex items-center gap-2 mb-3">
                <Zap className="w-4 h-4 text-zinc-500" /> Quick Actions
              </h2>
              <div className="space-y-1.5">
                {[
                  { to: '/scan', label: 'Scan a URL', icon: Globe },
                  { to: '/scan', label: 'Analyze an Email', icon: Mail },
                  { to: '/report', label: 'View Full Reports', icon: FileText },
                  { to: '/settings', label: 'Account Settings', icon: Settings },
                ].map(({ to, label, icon: Icon }) => (
                  <Link key={label} to={to} className="flex items-center gap-3 px-3 py-2.5 rounded-xl hover:bg-zinc-800/60 text-zinc-400 hover:text-white transition-all group text-sm font-medium">
                    <Icon className="w-4 h-4 text-zinc-600 group-hover:text-blue-400 transition-colors" />
                    {label}
                    <ChevronRight className="w-3.5 h-3.5 ml-auto text-zinc-700 group-hover:text-zinc-400 transition-colors" />
                  </Link>
                ))}
              </div>
            </div>
          </motion.div>
        </div>

      </div>
    </div>
  );
}