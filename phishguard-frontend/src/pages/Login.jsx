import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Shield,
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  CheckCircle,
  AlertCircle,
  Loader2,
  Fingerprint,
  Zap,
  Globe,
  ShieldCheck
} from 'lucide-react';
import { useToast } from '../hooks/useToast';

const GoogleIcon = () => (
  <svg className="w-5 h-5" viewBox="0 0 24 24">
    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4" />
    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
  </svg>
);

// Floating particle animation
const FloatingParticle = ({ delay, size, x, y, duration }) => (
  <motion.div
    className="absolute rounded-full bg-blue-400/10"
    style={{ width: size, height: size, left: `${x}%`, top: `${y}%` }}
    animate={{
      y: [0, -30, 0],
      opacity: [0.2, 0.6, 0.2],
      scale: [1, 1.2, 1],
    }}
    transition={{ duration, delay, repeat: Infinity, ease: "easeInOut" }}
  />
);

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});
  const [focusedField, setFocusedField] = useState(null);
  const navigate = useNavigate();
  const { toast } = useToast();
  const emailRef = useRef(null);

  useEffect(() => {
    emailRef.current?.focus();
  }, []);

  // Real-time validation
  useEffect(() => {
    if (!touched.email && !touched.password) return;
    const newErrors = {};
    if (touched.email) {
      if (!email) newErrors.email = 'Email address is required';
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) newErrors.email = 'Enter a valid email address';
    }
    if (touched.password) {
      if (!password) newErrors.password = 'Password is required';
      else if (password.length < 6) newErrors.password = 'Must be at least 6 characters';
    }
    setErrors(prev => ({ ...prev, ...newErrors, ...(touched.email && !newErrors.email ? { email: undefined } : {}), ...(touched.password && !newErrors.password ? { password: undefined } : {}) }));
  }, [email, password, touched]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setTouched({ email: true, password: true });

    // Validate
    const newErrors = {};
    if (!email) newErrors.email = 'Email address is required';
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) newErrors.email = 'Enter a valid email address';
    if (!password) newErrors.password = 'Password is required';
    else if (password.length < 6) newErrors.password = 'Must be at least 6 characters';

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setLoading(true);
    setErrors({});

    try {
      const apiService = (await import('../services/api')).default;
      await apiService.login(email, password);
      const user = apiService.getUser();
      toast.success(`Welcome back, ${user.name || user.email}!`);
      window.location.href = '/dashboard';
    } catch (error) {
      const msg = error.message || 'Invalid email or password';
      toast.error(msg);
      setErrors({ general: msg });
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleLogin = async () => {
    setGoogleLoading(true);
    try {
      toast.error('Google OAuth requires a Google Cloud Client ID. Configure it in your environment variables (VITE_GOOGLE_CLIENT_ID) to enable this feature.');
    } finally {
      setGoogleLoading(false);
    }
  };

  const isFormValid = email && password && password.length >= 6 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

  // Particles for the side panel
  const particles = Array.from({ length: 12 }, (_, i) => ({
    delay: i * 0.5,
    size: 4 + Math.random() * 12,
    x: Math.random() * 100,
    y: Math.random() * 100,
    duration: 3 + Math.random() * 4,
  }));

  return (
    <div className="min-h-screen bg-zinc-950 flex">

      {/* Left Side — Branding Panel (hidden on mobile) */}
      <div className="hidden lg:flex lg:w-[45%] xl:w-[42%] relative overflow-hidden">
        {/* Animated gradient */}
        <div className="absolute inset-0 bg-gradient-to-br from-blue-600 via-indigo-700 to-purple-800" />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_40%,rgba(59,130,246,0.3),transparent_60%)]" />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_80%,rgba(147,51,234,0.25),transparent_50%)]" />

        {/* Grid overlay */}
        <div className="absolute inset-0 opacity-[0.04]"
          style={{
            backgroundImage: 'linear-gradient(rgba(255,255,255,.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.1) 1px, transparent 1px)',
            backgroundSize: '40px 40px'
          }}
        />

        {/* Floating particles */}
        {particles.map((p, i) => <FloatingParticle key={i} {...p} />)}

        {/* Content */}
        <div className="relative z-10 flex flex-col justify-between p-12 w-full">
          {/* Logo */}
          <div>
            <Link to="/" className="flex items-center gap-3 group">
              <div className="p-2.5 rounded-xl bg-white/10 backdrop-blur-xl border border-white/20 group-hover:bg-white/20 transition-all">
                <Shield className="w-7 h-7 text-white" />
              </div>
              <span className="text-xl font-black text-white tracking-tight">PhishGuard<span className="text-blue-300">AI</span></span>
            </Link>
          </div>

          {/* Hero text */}
          <div className="space-y-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2, duration: 0.6 }}
            >
              <h1 className="text-4xl xl:text-5xl font-black text-white leading-tight">
                Protect Your<br />
                <span className="bg-gradient-to-r from-blue-200 to-purple-200 bg-clip-text text-transparent">Digital Identity</span>
              </h1>
              <p className="mt-4 text-blue-100/70 text-lg max-w-md leading-relaxed">
                AI-powered phishing detection that keeps you safe from evolving cyber threats in real time.
              </p>
            </motion.div>

            {/* Feature highlights */}
            <motion.div
              className="space-y-4"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.6 }}
            >
              {[
                { icon: Zap, text: "Real-time URL & email threat detection" },
                { icon: ShieldCheck, text: "Machine Learning powered analysis" },
                { icon: Globe, text: "Comprehensive domain intelligence" },
              ].map(({ icon: Icon, text }, i) => (
                <div key={i} className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-white/10 backdrop-blur">
                    <Icon className="w-4 h-4 text-blue-200" />
                  </div>
                  <span className="text-sm text-blue-100/80 font-medium">{text}</span>
                </div>
              ))}
            </motion.div>
          </div>

          {/* Bottom badges */}
          <div className="flex items-center gap-6">
            {['256-bit Encrypted', 'SOC2 Compliant', 'GDPR Ready'].map((badge, i) => (
              <div key={i} className="flex items-center gap-1.5 text-xs text-blue-200/50 font-semibold">
                <CheckCircle className="w-3 h-3" />
                {badge}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Side — Login Form */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-8 lg:p-12 relative">
        {/* Subtle bg glow */}
        <div className="absolute top-[-20%] right-[-10%] w-[50%] h-[50%] bg-blue-900/10 rounded-full blur-[120px] pointer-events-none" />
        <div className="absolute bottom-[-20%] left-[-10%] w-[40%] h-[40%] bg-indigo-900/10 rounded-full blur-[100px] pointer-events-none" />

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="w-full max-w-[420px] relative z-10"
        >
          {/* Mobile logo */}
          <div className="lg:hidden flex items-center gap-3 mb-8 justify-center">
            <div className="p-2.5 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 shadow-lg shadow-blue-500/25">
              <Shield className="w-7 h-7 text-white" />
            </div>
            <span className="text-xl font-black text-white tracking-tight">PhishGuard<span className="text-blue-400">AI</span></span>
          </div>

          {/* Header */}
          <div className="mb-8">
            <h2 className="text-3xl font-black text-white tracking-tight">Welcome back</h2>
            <p className="text-zinc-400 mt-2">Sign in to your account to continue</p>
          </div>

          {/* Google Login */}
          <button
            type="button"
            onClick={handleGoogleLogin}
            disabled={googleLoading || loading}
            className="w-full flex items-center justify-center gap-3 px-4 py-3.5 border border-zinc-700/80 rounded-xl bg-zinc-900/50 text-white hover:bg-zinc-800/80 hover:border-zinc-600 transition-all font-semibold shadow-sm disabled:opacity-60 disabled:cursor-not-allowed group"
          >
            {googleLoading ? (
              <Loader2 className="w-5 h-5 animate-spin text-zinc-400" />
            ) : (
              <>
                <GoogleIcon />
                <span className="text-sm">Continue with Google</span>
              </>
            )}
          </button>

          {/* Divider */}
          <div className="relative my-7">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-zinc-800" />
            </div>
            <div className="relative flex justify-center">
              <span className="px-4 text-xs font-semibold text-zinc-500 bg-zinc-950 uppercase tracking-widest">or sign in with email</span>
            </div>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5" noValidate>

            {/* Email Field */}
            <div className="space-y-1.5">
              <label htmlFor="login-email" className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Email Address</label>
              <div className="relative">
                <Mail className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'email' ? 'text-blue-400' : 'text-zinc-500'}`} />
                <input
                  ref={emailRef}
                  id="login-email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  onFocus={() => setFocusedField('email')}
                  onBlur={() => { setFocusedField(null); setTouched(t => ({ ...t, email: true })); }}
                  className={`w-full bg-zinc-900/60 border ${errors.email && touched.email ? 'border-red-500/60 focus:border-red-400 focus:ring-red-400/20' : 'border-zinc-800 focus:border-blue-500 focus:ring-blue-500/20'} rounded-xl py-3.5 pl-12 pr-4 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                  placeholder="you@example.com"
                  autoComplete="email"
                  disabled={loading}
                />
                {email && !errors.email && touched.email && (
                  <CheckCircle className="absolute right-4 top-1/2 -translate-y-1/2 w-4 h-4 text-green-400" />
                )}
              </div>
              <AnimatePresence>
                {errors.email && touched.email && (
                  <motion.p initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="text-red-400 text-xs ml-0.5 flex items-center gap-1 mt-1">
                    <AlertCircle className="w-3 h-3" /> {errors.email}
                  </motion.p>
                )}
              </AnimatePresence>
            </div>

            {/* Password Field */}
            <div className="space-y-1.5">
              <div className="flex justify-between items-center ml-0.5">
                <label htmlFor="login-password" className="text-xs font-bold text-zinc-400 uppercase tracking-wider">Password</label>
              </div>
              <div className="relative">
                <Lock className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'password' ? 'text-blue-400' : 'text-zinc-500'}`} />
                <input
                  id="login-password"
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  onFocus={() => setFocusedField('password')}
                  onBlur={() => { setFocusedField(null); setTouched(t => ({ ...t, password: true })); }}
                  className={`w-full bg-zinc-900/60 border ${errors.password && touched.password ? 'border-red-500/60 focus:border-red-400 focus:ring-red-400/20' : 'border-zinc-800 focus:border-blue-500 focus:ring-blue-500/20'} rounded-xl py-3.5 pl-12 pr-12 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                  placeholder="Enter your password"
                  autoComplete="current-password"
                  disabled={loading}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-zinc-300 transition-colors p-0.5"
                  tabIndex={-1}
                >
                  {showPassword ? <EyeOff className="w-[18px] h-[18px]" /> : <Eye className="w-[18px] h-[18px]" />}
                </button>
              </div>
              <AnimatePresence>
                {errors.password && touched.password && (
                  <motion.p initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="text-red-400 text-xs ml-0.5 flex items-center gap-1 mt-1">
                    <AlertCircle className="w-3 h-3" /> {errors.password}
                  </motion.p>
                )}
              </AnimatePresence>
            </div>

            {/* General Error */}
            <AnimatePresence>
              {errors.general && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  className="p-3.5 rounded-xl bg-red-500/8 border border-red-500/20 text-red-400 text-sm flex items-center gap-2.5"
                >
                  <AlertCircle className="w-4 h-4 flex-shrink-0" />
                  <span className="font-medium">{errors.general}</span>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Submit Button */}
            <button
              type="submit"
              id="login-submit"
              disabled={loading || !isFormValid}
              className={`w-full py-3.5 rounded-xl font-bold text-sm flex items-center justify-center gap-2 shadow-lg transition-all duration-300 ${loading || !isFormValid
                  ? 'bg-zinc-800 text-zinc-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-blue-600/25 hover:shadow-blue-500/40 active:scale-[0.98]'
                }`}
            >
              {loading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  Sign In
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>

          {/* Footer */}
          <div className="mt-8 text-center">
            <p className="text-zinc-500 text-sm">
              Don't have an account?{' '}
              <Link to="/register" className="text-blue-400 hover:text-blue-300 font-bold hover:underline transition-colors">
                Create one free
              </Link>
            </p>
          </div>

          {/* Security note */}
          <div className="mt-6 flex items-center justify-center gap-2 text-zinc-600 text-xs">
            <Fingerprint className="w-3.5 h-3.5" />
            <span>Secured with 256-bit SSL encryption</span>
          </div>
        </motion.div>
      </div>
    </div>
  );
}