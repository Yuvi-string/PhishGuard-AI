import React, { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FileText,
  BarChart3,
  AlertTriangle,
  CheckCircle,
  Download,
  Calendar,
  ShieldAlert,
  Search,
  ArrowUpRight,
  Filter,
  MoreVertical,
  X,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
  Shield,
  Clock,
  Globe,
  Mail,
  RefreshCw,
  SearchCode,
  LineChart,
  HardDrive
} from 'lucide-react';
import apiService from '../services/api';

// --- Sub-components ---

const StatCard = ({ title, value, icon: Icon, color, trend }) => {
  const colors = {
    blue: 'bg-blue-500/10 text-blue-400 border-blue-500/20 shadow-blue-500/5',
    emerald: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20 shadow-emerald-500/5',
    red: 'bg-red-500/10 text-red-500 border-red-500/20 shadow-red-500/5',
    indigo: 'bg-indigo-500/10 text-indigo-400 border-indigo-500/20 shadow-indigo-500/5'
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-zinc-900/50 backdrop-blur-md rounded-[2rem] p-6 border border-zinc-800 shadow-xl group hover:border-zinc-700 transition-all ${colors[color]}`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className={`p-3 rounded-2xl border ${colors[color]} relative overflow-hidden group-hover:scale-110 transition-transform`}>
          <Icon className="w-5 h-5 relative z-10" />
          <div className="absolute inset-0 bg-white/5 opacity-0 group-hover:opacity-100 transition-opacity" />
        </div>
        {trend && (
          <span className="flex items-center gap-1 text-[10px] font-black uppercase tracking-widest bg-emerald-500/10 text-emerald-400 px-2.5 py-1 rounded-full border border-emerald-500/10">
            <ArrowUpRight className="w-3 h-3" /> {trend}
          </span>
        )}
      </div>
      <div>
        <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-zinc-500 mb-1">{title}</h4>
        <p className="text-3xl font-black text-white tracking-tight">{value}</p>
      </div>
    </motion.div>
  );
};

export default function Report() {
  const [reports, setReports] = useState([]);
  const [stats, setStats] = useState({
    totalScans: 0,
    threatsDetected: 0,
    safeContent: 0,
    accuracy: '0%',
    threatRate: 0
  });
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('ALL');

  const fetchData = async () => {
    try {
      setLoading(true);
      const [statsData, history] = await Promise.all([
        apiService.getStats(),
        apiService.getScanHistory()
      ]);

      setStats({
        totalScans: statsData.totalScans || 0,
        threatsDetected: statsData.threatsDetected || 0,
        safeContent: statsData.safeScans || 0,
        accuracy: (statsData.accuracy || 98.5) + '%',
        threatRate: statsData.threatRate || 0
      });

      const formattedReports = history.map(item => ({
        id: item.id || Math.random(),
        date: new Date(item.timestamp).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' }),
        time: new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        type: item.type,
        target: item.target,
        isSafe: item.isSafe,
        confidence: (item.confidence * 100).toFixed(1),
        rawTimestamp: item.timestamp
      }));
      setReports(formattedReports);
    } catch (error) {
      console.error('Telemetery fetch failure:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const filteredReports = useMemo(() => {
    return reports.filter(r => {
      const matchSearch = r.target.toLowerCase().includes(searchTerm.toLowerCase());
      const matchType = filterType === 'ALL' || r.type.toUpperCase() === filterType;
      return matchSearch && matchType;
    });
  }, [reports, searchTerm, filterType]);

  return (
    <div className="min-h-screen bg-zinc-950 pt-24 pb-16 font-sans relative overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[300px] bg-blue-600/5 blur-[120px] rounded-full pointer-events-none" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 space-y-12">

        {/* ─── HEADER SECTION ─── */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-8">
          <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}>
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2.5 bg-blue-500/10 border border-blue-500/20 rounded-xl">
                <HardDrive className="w-5 h-5 text-blue-400" />
              </div>
              <h1 className="text-4xl font-black text-white tracking-tight">Intelligence Ledger</h1>
            </div>
            <p className="text-zinc-500 text-lg font-medium leading-relaxed max-w-2xl">
              Chronological security log of all processed assets and telemetry records.
            </p>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }}
            className="flex items-center gap-3"
          >
            <button
              onClick={() => window.print()}
              className="px-5 py-3 bg-zinc-900 border border-zinc-800 text-zinc-400 rounded-2xl text-xs font-black uppercase tracking-widest hover:text-white hover:bg-zinc-800 transition-all flex items-center gap-2.5"
            >
              <Download className="w-4 h-4" /> Export Report PDF
            </button>
            <button
              onClick={fetchData}
              disabled={loading}
              className="p-3 bg-blue-600 text-white rounded-2xl shadow-xl shadow-blue-500/20 hover:scale-105 transition-all flex items-center justify-center disabled:opacity-50"
            >
              <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </motion.div>
        </div>

        {/* ─── METRIC GRID ─── */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard title="Processed Assets" value={stats.totalScans} icon={RefreshCw} color="blue" trend="12.4%" />
          <StatCard title="Detected Threats" value={stats.threatsDetected} icon={ShieldAlert} color="red" trend="5.1%" />
          <StatCard title="Safety Integrity" value={stats.safeContent} icon={CheckCircle} color="emerald" trend="9.8%" />
          <StatCard title="AI Precision" value={stats.accuracy} icon={LineChart} color="indigo" />
        </div>

        {/* ─── MAIN INTELLIGENCE GRID ─── */}
        <motion.div
          initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }}
          className="bg-zinc-900/40 backdrop-blur-xl rounded-[2.5rem] border border-zinc-800 shadow-2xl overflow-hidden shadow-blue-500/5"
        >
          {/* Toolbar */}
          <div className="px-8 py-6 border-b border-zinc-800/80 flex flex-col md:flex-row md:items-center justify-between gap-6 bg-zinc-900/60">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-zinc-800/50 rounded-2xl border border-zinc-800">
                <FileText className="w-5 h-5 text-zinc-500" />
              </div>
              <div>
                <h2 className="text-lg font-black text-white leading-tight">historical_traces.log</h2>
                <p className="text-xs text-zinc-600 font-black uppercase tracking-widest mt-0.5">Local encrypted record</p>
              </div>
            </div>

            <div className="flex flex-col sm:flex-row items-center gap-4">
              <div className="relative group">
                <Search className="w-4 h-4 absolute left-4 top-1/2 -translate-y-1/2 text-zinc-600 group-focus-within:text-blue-500 transition-colors" />
                <input
                  placeholder="Filter by target..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-11 pr-6 py-3 bg-zinc-950 border border-zinc-800 rounded-2xl text-[13px] font-medium text-white focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none w-full sm:w-72 transition-all placeholder-zinc-700"
                />
              </div>
              <div className="flex p-1.5 bg-zinc-950 border border-zinc-800 rounded-2xl">
                {['ALL', 'URL', 'EMAIL'].map(type => (
                  <button
                    key={type}
                    onClick={() => setFilterType(type)}
                    className={`px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-[0.2em] transition-all ${filterType === type ? 'bg-zinc-800 text-blue-400 shadow-lg' : 'text-zinc-600 hover:text-zinc-400'
                      }`}
                  >
                    {type}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="bg-zinc-950/30 text-zinc-600 font-black uppercase text-[10px] tracking-[0.25em] border-b border-zinc-800/80">
                  <th className="px-8 py-5">Event Sequence</th>
                  <th className="px-8 py-5">Intel Source</th>
                  <th className="px-8 py-5">Target Resource</th>
                  <th className="px-8 py-5">Integrity Status</th>
                  <th className="px-8 py-5 text-right">Confidence Factor</th>
                  <th className="px-8 py-5"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/50">
                <AnimatePresence>
                  {filteredReports.length > 0 ? (
                    filteredReports.map((report, idx) => (
                      <motion.tr
                        key={report.id}
                        initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                        transition={{ delay: idx * 0.05 }}
                        className="hover:bg-zinc-800/30 transition-all group"
                      >
                        <td className="px-8 py-5">
                          <div className="flex items-center gap-4">
                            <div className="text-[10px] font-black text-white py-1 px-2.5 bg-zinc-800 rounded-lg border border-zinc-700 font-mono">
                              #{reports.length - reports.indexOf(report)}
                            </div>
                            <div>
                              <div className="text-[13px] font-black text-zinc-300">{report.date}</div>
                              <div className="text-[11px] text-zinc-600 font-mono mt-0.5">{report.time}</div>
                            </div>
                          </div>
                        </td>
                        <td className="px-8 py-5">
                          <div className={`flex items-center gap-2.5 px-3 py-1.5 rounded-xl border w-fit ${report.type === 'URL'
                            ? 'bg-blue-500/5 text-blue-400 border-blue-500/10'
                            : 'bg-indigo-500/5 text-indigo-400 border-indigo-500/10'
                            }`}>
                            {report.type === 'URL' ? <Globe className="w-3.5 h-3.5" /> : <Mail className="w-3.5 h-3.5" />}
                            <span className="text-[10px] font-black tracking-widest uppercase">{report.type}</span>
                          </div>
                        </td>
                        <td className="px-8 py-5">
                          <p className="text-[13px] font-bold text-zinc-300 truncate max-w-[280px] font-mono group-hover:text-white transition-colors" title={report.target}>
                            {report.target}
                          </p>
                        </td>
                        <td className="px-8 py-5">
                          {!report.isSafe ? (
                            <div className="flex items-center gap-2 text-red-500 bg-red-500/10 px-3 py-1.5 rounded-xl w-fit border border-red-500/10">
                              <ShieldAlert className="w-3.5 h-3.5" />
                              <span className="text-[10px] font-black uppercase tracking-widest pr-1">Detected Threat</span>
                            </div>
                          ) : (
                            <div className="flex items-center gap-2 text-emerald-500 bg-emerald-500/10 px-3 py-1.5 rounded-xl w-fit border border-emerald-500/10">
                              <Shield className="w-3.5 h-3.5" />
                              <span className="text-[10px] font-black uppercase tracking-widest pr-1">Verified Asset</span>
                            </div>
                          )}
                        </td>
                        <td className="px-8 py-5 text-right">
                          <div className="flex flex-col items-end gap-1.5">
                            <span className="text-[13px] font-black text-white">{report.confidence}%</span>
                            <div className="w-20 h-1 bg-zinc-800 rounded-full overflow-hidden">
                              <motion.div
                                initial={{ width: 0 }}
                                animate={{ width: `${report.confidence}%` }}
                                className={`h-full rounded-full ${!report.isSafe ? 'bg-red-500' : 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]'}`}
                              />
                            </div>
                          </div>
                        </td>
                        <td className="px-8 py-5">
                          <button className="p-2 text-zinc-700 hover:text-blue-400 transition-all hover:bg-blue-500/10 rounded-xl">
                            <ArrowUpRight className="w-4 h-4" />
                          </button>
                        </td>
                      </motion.tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan="6" className="px-8 py-24 text-center">
                        <div className="flex flex-col items-center justify-center opacity-40">
                          <SearchCode className="w-16 h-16 mb-6 text-zinc-400" />
                          <p className="text-xl font-black text-zinc-600 uppercase tracking-widest">Spectral Zero</p>
                          <p className="text-sm text-zinc-700 mt-2 font-medium">No intelligence records match current filters.</p>
                        </div>
                      </td>
                    </tr>
                  )}
                </AnimatePresence>
              </tbody>
            </table>
          </div>

          {/* Pagination Footer */}
          <div className="px-8 py-6 border-t border-zinc-800/80 bg-zinc-950/20 flex items-center justify-between">
            <p className="text-[10px] font-black text-zinc-600 uppercase tracking-[0.25em]">
              Showing {filteredReports.length} of {reports.length} security traces
            </p>
            <div className="flex gap-3">
              <button disabled className="px-5 py-2.5 bg-zinc-900 border border-zinc-800 rounded-xl text-[11px] font-bold text-zinc-600 disabled:opacity-30 flex items-center gap-2 transition-all">
                <ChevronLeft className="w-4 h-4" /> Sequence Break
              </button>
              <button disabled className="px-5 py-2.5 bg-zinc-900 border border-zinc-800 rounded-xl text-[11px] font-bold text-zinc-600 disabled:opacity-30 flex items-center gap-2 transition-all">
                Next Sequence <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}