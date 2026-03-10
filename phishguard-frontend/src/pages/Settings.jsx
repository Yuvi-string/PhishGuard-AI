import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  User,
  Shield,
  Key,
  Save,
  Eye,
  EyeOff,
  Bell,
  Smartphone,
  Check,
  ShieldCheck,
  Cpu,
  Fingerprint,
  Mail,
  Lock,
  ChevronRight,
  Monitor,
  Database,
  Globe,
  Trash2,
  AlertCircle,
  Clock
} from 'lucide-react';

export default function Settings() {
  const [activeTab, setActiveTab] = useState('profile');
  const [user] = useState({
    name: localStorage.getItem('userName') || 'Security Operator',
    email: localStorage.getItem('userEmail') || 'operator@phishguard.ai'
  });

  const [profile, setProfile] = useState({
    name: user.name,
    email: user.email,
    notifications: true,
    twoFactor: false,
    autoPurge: true
  });

  const [showPassword, setShowPassword] = useState(false);
  const [passwordForm, setPasswordForm] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });

  const [saved, setSaved] = useState(false);

  const handleProfileSave = () => {
    localStorage.setItem('userName', profile.name);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const handlePasswordChange = (e) => {
    e.preventDefault();
    if (passwordForm.newPassword === passwordForm.confirmPassword) {
      setSaved(true);
      setPasswordForm({ currentPassword: '', newPassword: '', confirmPassword: '' });
      setTimeout(() => setSaved(false), 2000);
    }
  };

  const tabs = [
    { id: 'profile', label: 'Identity', icon: User },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'system', label: 'Infrastructure', icon: Cpu },
  ];

  return (
    <div className="min-h-screen bg-zinc-950 pt-24 pb-16 font-sans relative overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-0 right-1/2 translate-x-1/2 w-[800px] h-[400px] bg-indigo-600/5 blur-[120px] rounded-full pointer-events-none" />

      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">

        {/* ─── HEADER ─── */}
        <div className="mb-12">
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-4 mb-3">
            <div className="p-3 bg-zinc-900 border border-zinc-800 rounded-2xl shadow-xl">
              <Fingerprint className="w-6 h-6 text-blue-400" />
            </div>
            <div>
              <h1 className="text-3xl font-black text-white tracking-tight">System Configuration</h1>
              <p className="text-zinc-500 text-sm font-bold uppercase tracking-widest mt-0.5">Control center for identity & security protocols</p>
            </div>
          </motion.div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">

          {/* ─── SIDE NAV (3/12) ─── */}
          <div className="lg:col-span-3 space-y-4">
            <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-800 rounded-[2rem] p-3 shadow-2xl">
              {tabs.map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-5 py-4 rounded-2xl text-[11px] font-black uppercase tracking-[0.2em] transition-all group ${activeTab === tab.id
                    ? 'bg-blue-600 text-white shadow-xl shadow-blue-500/20'
                    : 'text-zinc-500 hover:text-zinc-300 hover:bg-zinc-800/50'
                    }`}
                >
                  <tab.icon className={`w-4 h-4 ${activeTab === tab.id ? 'text-white' : 'text-zinc-600 group-hover:text-zinc-400'}`} />
                  {tab.label}
                  {activeTab === tab.id && <ChevronRight className="ml-auto w-3.5 h-3.5 opacity-50" />}
                </button>
              ))}
            </div>

            {/* Account Status Card */}
            <div className="bg-gradient-to-br from-zinc-900 to-zinc-950 border border-zinc-800 rounded-[2rem] p-6 shadow-xl relative overflow-hidden">
              <div className="absolute top-0 right-0 p-4 opacity-5">
                <ShieldCheck className="w-20 h-20 text-white" />
              </div>
              <h5 className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em] mb-4">Integrity Level</h5>
              <div className="flex items-center gap-3 mb-2">
                <div className="w-2 h-2 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]" />
                <span className="text-lg font-black text-white">Advanced</span>
              </div>
              <p className="text-[11px] text-zinc-600 font-medium leading-relaxed">System protocols are active and running at 98.4% efficiency.</p>
            </div>
          </div>

          {/* ─── MAIN CONTENT (9/12) ─── */}
          <div className="lg:col-span-9">
            <AnimatePresence mode="wait">

              {/* PROFILE TAB */}
              {activeTab === 'profile' && (
                <motion.div
                  key="profile"
                  initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}
                  className="bg-zinc-900/40 backdrop-blur-xl border border-zinc-800 rounded-[2.5rem] shadow-2xl overflow-hidden shadow-blue-500/5"
                >
                  <div className="p-8 border-b border-zinc-800 flex items-center gap-4 bg-zinc-900/50">
                    <div className="p-3 bg-blue-500/10 border border-blue-500/20 rounded-2xl">
                      <User className="w-5 h-5 text-blue-400" />
                    </div>
                    <div>
                      <h2 className="text-xl font-black text-white">Operator Profile</h2>
                      <p className="text-xs text-zinc-500 font-bold uppercase tracking-widest mt-0.5">Manage identity credentials</p>
                    </div>
                  </div>

                  <div className="p-8 space-y-8">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                      <FormGroup label="Designated Name" icon={User}>
                        <input
                          type="text"
                          value={profile.name}
                          onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                          className="w-full bg-zinc-950/80 border border-zinc-800 rounded-2xl px-5 py-4 text-white focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none transition-all font-bold placeholder-zinc-700 shadow-inner"
                        />
                      </FormGroup>
                      <FormGroup label="Communication Channel" icon={Mail}>
                        <input
                          type="email"
                          value={profile.email}
                          onChange={(e) => setProfile({ ...profile, email: e.target.value })}
                          className="w-full bg-zinc-950/80 border border-zinc-800 rounded-2xl px-5 py-4 text-white focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none transition-all font-bold placeholder-zinc-700 shadow-inner"
                        />
                      </FormGroup>
                    </div>

                    <div className="pt-4 flex items-center gap-6 border-t border-zinc-800/50">
                      <button
                        onClick={handleProfileSave}
                        className="px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white font-black uppercase tracking-widest text-[11px] rounded-2xl shadow-xl shadow-blue-500/20 active:scale-95 transition-all flex items-center gap-3 ring-1 ring-white/10"
                      >
                        <Save className="w-4 h-4" /> Save Trace
                      </button>
                      <AnimatePresence>
                        {saved && (
                          <motion.span
                            initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }}
                            className="text-emerald-400 text-xs font-black uppercase tracking-widest flex items-center gap-2 bg-emerald-500/10 px-4 py-2 rounded-xl border border-emerald-500/10 shadow-lg shadow-emerald-500/5"
                          >
                            <Check className="w-4 h-4" /> Protocol Updated
                          </motion.span>
                        )}
                      </AnimatePresence>
                    </div>
                  </div>
                </motion.div>
              )}

              {/* SECURITY TAB */}
              {activeTab === 'security' && (
                <motion.div
                  key="security"
                  initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}
                  className="space-y-6"
                >
                  <div className="bg-zinc-900/40 backdrop-blur-xl border border-zinc-800 rounded-[2.5rem] shadow-2xl overflow-hidden shadow-indigo-500/5">
                    <div className="p-8 border-b border-zinc-800 flex items-center gap-4 bg-zinc-900/50">
                      <div className="p-3 bg-indigo-500/10 border border-indigo-500/20 rounded-2xl">
                        <Lock className="w-5 h-5 text-indigo-400" />
                      </div>
                      <div>
                        <h2 className="text-xl font-black text-white">Security Protocols</h2>
                        <p className="text-xs text-zinc-500 font-bold uppercase tracking-widest mt-0.5">Authorization & Guard settings</p>
                      </div>
                    </div>

                    <div className="p-8 space-y-6">
                      <ToggleGroup
                        icon={Smartphone} label="Two-Factor Intelligence" desc="Biometric or hardware token required for login."
                        checked={profile.twoFactor} onChange={(val) => setProfile({ ...profile, twoFactor: val })}
                      />
                      <ToggleGroup
                        icon={Bell} label="Passive Threat Alerts" desc="Immediate notification on unauthorized attempts."
                        checked={profile.notifications} onChange={(val) => setProfile({ ...profile, notifications: val })}
                      />
                    </div>
                  </div>

                  <div className="bg-zinc-900/40 backdrop-blur-xl border border-zinc-800 rounded-[2.5rem] shadow-2xl overflow-hidden shadow-zinc-500/5">
                    <div className="p-8 border-b border-zinc-800 flex items-center gap-4 bg-zinc-900/50">
                      <div className="p-3 bg-zinc-800 border border-zinc-700 rounded-2xl">
                        <Key className="w-5 h-5 text-zinc-400" />
                      </div>
                      <div>
                        <h2 className="text-xl font-black text-white">Cipher Update</h2>
                        <p className="text-xs text-zinc-500 font-bold uppercase tracking-widest mt-0.5">Re-encrypt your account password</p>
                      </div>
                    </div>

                    <form onSubmit={handlePasswordChange} className="p-8 space-y-8">
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        <div className="md:col-span-2">
                          <FormGroup label="Current Encryption Key" icon={Lock}>
                            <div className="relative">
                              <input
                                type={showPassword ? "text" : "password"}
                                value={passwordForm.currentPassword}
                                onChange={(e) => setPasswordForm({ ...passwordForm, currentPassword: e.target.value })}
                                className="w-full bg-zinc-950 border border-zinc-800 rounded-2xl px-5 py-4 text-white focus:ring-2 focus:ring-blue-500/20 outline-none pr-14 transition-all font-bold font-mono"
                              />
                              <button
                                type="button"
                                onClick={() => setShowPassword(!showPassword)}
                                className="absolute right-5 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-white transition-colors"
                              >
                                {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                              </button>
                            </div>
                          </FormGroup>
                        </div>
                        <FormGroup label="New Cipher Sequence" icon={Key}>
                          <input
                            type="password"
                            value={passwordForm.newPassword}
                            onChange={(e) => setPasswordForm({ ...passwordForm, newPassword: e.target.value })}
                            className="w-full bg-zinc-950 border border-zinc-800 rounded-2xl px-5 py-4 text-white focus:ring-2 focus:ring-blue-500/20 outline-none transition-all font-bold font-mono shadow-inner"
                          />
                        </FormGroup>
                        <FormGroup label="Confirm Sequence" icon={Key}>
                          <input
                            type="password"
                            value={passwordForm.confirmPassword}
                            onChange={(e) => setPasswordForm({ ...passwordForm, confirmPassword: e.target.value })}
                            className="w-full bg-zinc-950 border border-zinc-800 rounded-2xl px-5 py-4 text-white focus:ring-2 focus:ring-blue-500/20 outline-none transition-all font-bold font-mono shadow-inner"
                          />
                        </FormGroup>
                      </div>
                      <div className="pt-4 border-t border-zinc-800/50">
                        <button
                          type="submit"
                          className="px-8 py-4 bg-indigo-600 hover:bg-indigo-500 text-white font-black uppercase tracking-widest text-[11px] rounded-2xl shadow-xl shadow-indigo-500/20 transition-all flex items-center gap-3 active:scale-95 ring-1 ring-white/10"
                        >
                          <Key className="w-4 h-4" /> Reset Security Cipher
                        </button>
                      </div>
                    </form>
                  </div>
                </motion.div>
              )}

              {/* SYSTEM TAB */}
              {activeTab === 'system' && (
                <motion.div
                  key="system"
                  initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}
                  className="space-y-6"
                >
                  <div className="bg-zinc-900/40 backdrop-blur-xl border border-zinc-800 rounded-[2.5rem] shadow-2xl overflow-hidden">
                    <div className="p-8 border-b border-zinc-800 flex items-center gap-4 bg-zinc-900/50">
                      <div className="p-3 bg-blue-500/10 border border-blue-500/20 rounded-2xl">
                        <Cpu className="w-5 h-5 text-blue-400" />
                      </div>
                      <div>
                        <h2 className="text-xl font-black text-white">Infrastructure Engine</h2>
                        <p className="text-xs text-zinc-500 font-bold uppercase tracking-widest mt-0.5">Global node & data management</p>
                      </div>
                    </div>

                    <div className="p-8 space-y-6">
                      <div className="bg-zinc-950/50 border border-zinc-800 rounded-3xl p-6 flex items-center justify-between group">
                        <div className="flex items-center gap-5">
                          <div className="p-4 bg-zinc-900 rounded-2xl border border-zinc-800 group-hover:border-blue-500/30 transition-colors">
                            <Monitor className="w-6 h-6 text-zinc-500 group-hover:text-blue-400" />
                          </div>
                          <div>
                            <h4 className="font-black text-white text-sm uppercase tracking-tight">Active Analytics Nodes</h4>
                            <p className="text-xs text-zinc-600 font-medium">Currently synced with 4 global AI nodes.</p>
                          </div>
                        </div>
                        <span className="text-[10px] font-black text-emerald-500 bg-emerald-500/10 px-3 py-1.5 rounded-xl border border-emerald-500/10 uppercase tracking-widest">Optimized</span>
                      </div>

                      <ToggleGroup
                        icon={Database} label="Auto-Purge Telemetry" desc="Automatically delete scan history older than 90 days."
                        checked={profile.autoPurge} onChange={(val) => setProfile({ ...profile, autoPurge: val })}
                      />

                      <div className="pt-8 flex flex-col sm:flex-row gap-4">
                        <button
                          onClick={async () => {
                            if (window.confirm('Delete ALL historical data? This cannot be undone.')) {
                              try {
                                await import('../services/api').then(m => m.default.deleteScanHistory());
                                alert('System reset complete.');
                              } catch (e) { alert('Reset failed'); }
                            }
                          }}
                          className="flex-1 px-6 py-4 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-black uppercase tracking-widest text-[11px] rounded-2xl transition-all flex items-center justify-center gap-3"
                        >
                          <Trash2 className="w-4 h-4 text-zinc-500" /> Reset System Data
                        </button>
                        <button className="flex-1 px-6 py-4 bg-red-600/10 hover:bg-red-600/20 text-red-500 border border-red-500/20 font-black uppercase tracking-widest text-[11px] rounded-2xl transition-all flex items-center justify-center gap-3 group">
                          <AlertCircle className="w-4 h-4 text-red-400 group-hover:scale-110 transition-transform" /> Deactivate Station
                        </button>
                      </div>
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </div>
  );
}

// --- UTILS ---

const FormGroup = ({ label, icon: Icon, children }) => (
  <div className="space-y-3">
    <label className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em] flex items-center gap-2">
      <Icon className="w-3.5 h-3.5" /> {label}
    </label>
    {children}
  </div>
);

const ToggleGroup = ({ icon: Icon, label, desc, checked, onChange }) => (
  <div className="flex items-center justify-between p-6 rounded-[2rem] border border-zinc-800/80 bg-zinc-950/20 hover:bg-zinc-800/30 transition-all group">
    <div className="flex items-start gap-4">
      <div className="p-3.5 bg-zinc-900 rounded-2xl border border-zinc-800 group-hover:border-zinc-700 transition-colors">
        <Icon className="w-5 h-5 text-zinc-500 group-hover:text-blue-400 transition-colors" />
      </div>
      <div>
        <h3 className="font-black text-white text-[13px] uppercase tracking-tight">{label}</h3>
        <p className="text-zinc-600 text-xs font-medium mt-0.5">{desc}</p>
      </div>
    </div>
    <label className="relative inline-flex items-center cursor-pointer">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        className="sr-only peer"
      />
      <div className={`
                w-12 h-6.5 bg-zinc-800 rounded-full peer 
                peer-focus:ring-4 peer-focus:ring-blue-500/10 
                peer-checked:after:translate-x-full peer-checked:after:border-white 
                after:content-[''] after:absolute after:top-[3px] after:left-[3px] 
                after:bg-zinc-400 after:border-zinc-700 after:border after:rounded-full after:h-5 after:w-5 after:transition-all 
                peer-checked:bg-blue-600 peer-checked:after:bg-white
            `}></div>
    </label>
  </div>
);