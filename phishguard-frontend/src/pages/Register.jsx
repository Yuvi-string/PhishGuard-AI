import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Shield,
  Mail,
  Lock,
  Eye,
  EyeOff,
  User,
  ArrowRight,
  CheckCircle,
  AlertCircle,
  Loader2,
  Fingerprint,
  Zap,
  Globe,
  ShieldCheck,
  Check,
  X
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

// Floating particle
const FloatingParticle = ({ delay, size, x, y, duration }) => (
  <motion.div
    className="absolute rounded-full bg-indigo-400/10"
    style={{ width: size, height: size, left: `${x}%`, top: `${y}%` }}
    animate={{ y: [0, -25, 0], opacity: [0.2, 0.5, 0.2], scale: [1, 1.15, 1] }}
    transition={{ duration, delay, repeat: Infinity, ease: "easeInOut" }}
  />
);

// Password strength calculator
const getPasswordStrength = (password) => {
  if (!password) return { score: 0, label: '', color: '' };
  let score = 0;
  if (password.length >= 6) score++;
  if (password.length >= 8) score++;
  if (/[A-Z]/.test(password)) score++;
  if (/[0-9]/.test(password)) score++;
  if (/[^A-Za-z0-9]/.test(password)) score++;

  if (score <= 1) return { score: 1, label: 'Weak', color: 'bg-red-500' };
  if (score <= 2) return { score: 2, label: 'Fair', color: 'bg-orange-500' };
  if (score <= 3) return { score: 3, label: 'Good', color: 'bg-yellow-500' };
  if (score <= 4) return { score: 4, label: 'Strong', color: 'bg-green-500' };
  return { score: 5, label: 'Excellent', color: 'bg-emerald-400' };
};

// Password requirement check
const PasswordRequirement = ({ met, label }) => (
  <motion.div
    className="flex items-center gap-2 text-xs"
    initial={false}
    animate={{ opacity: 1 }}
  >
    {met ? (
      <Check className="w-3.5 h-3.5 text-green-400" />
    ) : (
      <X className="w-3.5 h-3.5 text-zinc-600" />
    )}
    <span className={met ? 'text-green-400/80' : 'text-zinc-600'}>{label}</span>
  </motion.div>
);

export default function Register() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: ''
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});
  const [focusedField, setFocusedField] = useState(null);
  const [step, setStep] = useState(1); // 1 = name+email, 2 = password
  const navigate = useNavigate();
  const { toast } = useToast();
  const nameRef = useRef(null);

  useEffect(() => {
    nameRef.current?.focus();
  }, []);

  const passwordStrength = getPasswordStrength(formData.password);

  const passwordRequirements = [
    { met: formData.password.length >= 6, label: 'At least 6 characters' },
    { met: /[A-Z]/.test(formData.password), label: 'One uppercase letter' },
    { met: /[0-9]/.test(formData.password), label: 'One number' },
    { met: /[^A-Za-z0-9]/.test(formData.password), label: 'One special character' },
  ];

  // Real-time validation
  useEffect(() => {
    const newErrors = {};
    if (touched.name) {
      if (!formData.name) newErrors.name = 'Full name is required';
      else if (formData.name.length < 2) newErrors.name = 'Name must be at least 2 characters';
    }
    if (touched.email) {
      if (!formData.email) newErrors.email = 'Email is required';
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) newErrors.email = 'Enter a valid email';
    }
    if (touched.password) {
      if (!formData.password) newErrors.password = 'Password is required';
      else if (formData.password.length < 6) newErrors.password = 'Minimum 6 characters';
    }
    if (touched.confirmPassword) {
      if (formData.password !== formData.confirmPassword) newErrors.confirmPassword = 'Passwords do not match';
    }
    setErrors(prev => {
      const cleaned = { ...prev };
      ['name', 'email', 'password', 'confirmPassword'].forEach(field => {
        if (newErrors[field]) cleaned[field] = newErrors[field];
        else if (touched[field]) delete cleaned[field];
      });
      return cleaned;
    });
  }, [formData, touched]);

  const update = (field, value) => setFormData(prev => ({ ...prev, [field]: value }));
  const blur = (field) => {
    setFocusedField(null);
    setTouched(t => ({ ...t, [field]: true }));
  };

  const canProceedStep1 = formData.name.length >= 2 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email);
  const canSubmit = canProceedStep1 && formData.password.length >= 6 && formData.password === formData.confirmPassword;

  const handleNextStep = (e) => {
    e.preventDefault();
    setTouched({ name: true, email: true });
    if (canProceedStep1) {
      setStep(2);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setTouched({ name: true, email: true, password: true, confirmPassword: true });

    if (!canSubmit) return;

    setLoading(true);
    setErrors({});

    try {
      const apiService = (await import('../services/api')).default;
      await apiService.register(formData.name, formData.email, formData.password);
      toast.success('Account created successfully! Please sign in.');
      navigate('/login');
    } catch (error) {
      const msg = error.message || 'Registration failed';
      toast.error(msg);
      setErrors({ general: msg });
      // If it's a duplicate email error, go back to step 1
      if (msg.toLowerCase().includes('already') || msg.toLowerCase().includes('email')) {
        setStep(1);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleRegister = async () => {
    setGoogleLoading(true);
    try {
      toast.error('Google OAuth requires a Google Cloud Client ID. Configure it in your environment variables (VITE_GOOGLE_CLIENT_ID) to enable this feature.');
    } finally {
      setGoogleLoading(false);
    }
  };

  const particles = Array.from({ length: 12 }, (_, i) => ({
    delay: i * 0.4,
    size: 4 + Math.random() * 12,
    x: Math.random() * 100,
    y: Math.random() * 100,
    duration: 3 + Math.random() * 4,
  }));

  return (
    <div className="min-h-screen bg-zinc-950 flex">

      {/* Left Side — Branding Panel */}
      <div className="hidden lg:flex lg:w-[45%] xl:w-[42%] relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-600 via-purple-700 to-fuchsia-800" />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_50%,rgba(99,102,241,0.3),transparent_60%)]" />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_80%_70%,rgba(192,38,211,0.2),transparent_50%)]" />

        {/* Grid */}
        <div className="absolute inset-0 opacity-[0.04]"
          style={{
            backgroundImage: 'linear-gradient(rgba(255,255,255,.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.1) 1px, transparent 1px)',
            backgroundSize: '40px 40px'
          }}
        />

        {particles.map((p, i) => <FloatingParticle key={i} {...p} />)}

        <div className="relative z-10 flex flex-col justify-between p-12 w-full">
          <div>
            <Link to="/" className="flex items-center gap-3 group">
              <div className="p-2.5 rounded-xl bg-white/10 backdrop-blur-xl border border-white/20 group-hover:bg-white/20 transition-all">
                <Shield className="w-7 h-7 text-white" />
              </div>
              <span className="text-xl font-black text-white tracking-tight">PhishGuard<span className="text-purple-200">AI</span></span>
            </Link>
          </div>

          <div className="space-y-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2, duration: 0.6 }}
            >
              <h1 className="text-4xl xl:text-5xl font-black text-white leading-tight">
                Join the Secure<br />
                <span className="bg-gradient-to-r from-purple-200 to-pink-200 bg-clip-text text-transparent">Network Today</span>
              </h1>
              <p className="mt-4 text-purple-100/70 text-lg max-w-md leading-relaxed">
                Create your free account and start detecting phishing threats with our AI-powered platform.
              </p>
            </motion.div>

            <motion.div
              className="space-y-4"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.6 }}
            >
              {[
                { icon: Zap, text: "Instant account setup — scan in seconds" },
                { icon: ShieldCheck, text: "Free threat scanning forever" },
                { icon: Globe, text: "Full URL & email analysis reports" },
              ].map(({ icon: Icon, text }, i) => (
                <div key={i} className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-white/10 backdrop-blur">
                    <Icon className="w-4 h-4 text-purple-200" />
                  </div>
                  <span className="text-sm text-purple-100/80 font-medium">{text}</span>
                </div>
              ))}
            </motion.div>
          </div>

          <div className="flex items-center gap-6">
            {['256-bit Encrypted', 'SOC2 Compliant', 'GDPR Ready'].map((badge, i) => (
              <div key={i} className="flex items-center gap-1.5 text-xs text-purple-200/50 font-semibold">
                <CheckCircle className="w-3 h-3" />
                {badge}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Side — Registration Form */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-8 lg:p-12 relative">
        <div className="absolute top-[-20%] right-[-10%] w-[50%] h-[50%] bg-indigo-900/10 rounded-full blur-[120px] pointer-events-none" />
        <div className="absolute bottom-[-20%] left-[-10%] w-[40%] h-[40%] bg-purple-900/10 rounded-full blur-[100px] pointer-events-none" />

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="w-full max-w-[420px] relative z-10"
        >
          {/* Mobile logo */}
          <div className="lg:hidden flex items-center gap-3 mb-8 justify-center">
            <div className="p-2.5 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 shadow-lg shadow-indigo-500/25">
              <Shield className="w-7 h-7 text-white" />
            </div>
            <span className="text-xl font-black text-white tracking-tight">PhishGuard<span className="text-indigo-400">AI</span></span>
          </div>

          {/* Header */}
          <div className="mb-8">
            <h2 className="text-3xl font-black text-white tracking-tight">Create account</h2>
            <p className="text-zinc-400 mt-2">
              {step === 1 ? "Let's start with your basic info" : "Now set a secure password"}
            </p>
          </div>

          {/* Step indicators */}
          <div className="flex items-center gap-2 mb-7">
            <div className={`h-1 rounded-full flex-1 transition-all duration-300 ${step >= 1 ? 'bg-indigo-500' : 'bg-zinc-800'}`} />
            <div className={`h-1 rounded-full flex-1 transition-all duration-300 ${step >= 2 ? 'bg-indigo-500' : 'bg-zinc-800'}`} />
          </div>

          {/* Google Login (only on step 1) */}
          {step === 1 && (
            <>
              <button
                type="button"
                onClick={handleGoogleRegister}
                disabled={googleLoading || loading}
                className="w-full flex items-center justify-center gap-3 px-4 py-3.5 border border-zinc-700/80 rounded-xl bg-zinc-900/50 text-white hover:bg-zinc-800/80 hover:border-zinc-600 transition-all font-semibold shadow-sm disabled:opacity-60 disabled:cursor-not-allowed"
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

              <div className="relative my-7">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-zinc-800" />
                </div>
                <div className="relative flex justify-center">
                  <span className="px-4 text-xs font-semibold text-zinc-500 bg-zinc-950 uppercase tracking-widest">or register with email</span>
                </div>
              </div>
            </>
          )}

          {/* STEP 1: Name + Email */}
          <AnimatePresence mode="wait">
            {step === 1 && (
              <motion.form
                key="step1"
                onSubmit={handleNextStep}
                className="space-y-5"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.3 }}
                noValidate
              >
                {/* Name */}
                <div className="space-y-1.5">
                  <label htmlFor="register-name" className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Full Name</label>
                  <div className="relative">
                    <User className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'name' ? 'text-indigo-400' : 'text-zinc-500'}`} />
                    <input
                      ref={nameRef}
                      id="register-name"
                      type="text"
                      value={formData.name}
                      onChange={(e) => update('name', e.target.value)}
                      onFocus={() => setFocusedField('name')}
                      onBlur={() => blur('name')}
                      className={`w-full bg-zinc-900/60 border ${errors.name && touched.name ? 'border-red-500/60 focus:border-red-400 focus:ring-red-400/20' : 'border-zinc-800 focus:border-indigo-500 focus:ring-indigo-500/20'} rounded-xl py-3.5 pl-12 pr-4 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                      placeholder="John Doe"
                      autoComplete="name"
                      disabled={loading}
                    />
                    {formData.name.length >= 2 && !errors.name && touched.name && (
                      <CheckCircle className="absolute right-4 top-1/2 -translate-y-1/2 w-4 h-4 text-green-400" />
                    )}
                  </div>
                  <AnimatePresence>
                    {errors.name && touched.name && (
                      <motion.p initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="text-red-400 text-xs ml-0.5 flex items-center gap-1 mt-1">
                        <AlertCircle className="w-3 h-3" /> {errors.name}
                      </motion.p>
                    )}
                  </AnimatePresence>
                </div>

                {/* Email */}
                <div className="space-y-1.5">
                  <label htmlFor="register-email" className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Email Address</label>
                  <div className="relative">
                    <Mail className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'email' ? 'text-indigo-400' : 'text-zinc-500'}`} />
                    <input
                      id="register-email"
                      type="email"
                      value={formData.email}
                      onChange={(e) => update('email', e.target.value)}
                      onFocus={() => setFocusedField('email')}
                      onBlur={() => blur('email')}
                      className={`w-full bg-zinc-900/60 border ${errors.email && touched.email ? 'border-red-500/60 focus:border-red-400 focus:ring-red-400/20' : 'border-zinc-800 focus:border-indigo-500 focus:ring-indigo-500/20'} rounded-xl py-3.5 pl-12 pr-4 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                      placeholder="you@example.com"
                      autoComplete="email"
                      disabled={loading}
                    />
                    {/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email) && touched.email && (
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

                <button
                  type="submit"
                  disabled={!canProceedStep1}
                  className={`w-full py-3.5 rounded-xl font-bold text-sm flex items-center justify-center gap-2 shadow-lg transition-all duration-300 ${!canProceedStep1
                      ? 'bg-zinc-800 text-zinc-500 cursor-not-allowed'
                      : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white shadow-indigo-600/25 hover:shadow-indigo-500/40 active:scale-[0.98]'
                    }`}
                >
                  Continue <ArrowRight className="w-4 h-4" />
                </button>
              </motion.form>
            )}

            {/* STEP 2: Password */}
            {step === 2 && (
              <motion.form
                key="step2"
                onSubmit={handleSubmit}
                className="space-y-5"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ duration: 0.3 }}
                noValidate
              >
                {/* Back button */}
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="flex items-center gap-1.5 text-sm text-zinc-500 hover:text-zinc-300 transition-colors mb-2"
                >
                  <ArrowRight className="w-3.5 h-3.5 rotate-180" />
                  Back
                </button>

                {/* User info summary */}
                <div className="bg-zinc-900/60 border border-zinc-800 rounded-xl p-4 flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-indigo-500/10">
                    <User className="w-4 h-4 text-indigo-400" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-white truncate">{formData.name}</p>
                    <p className="text-xs text-zinc-500 truncate">{formData.email}</p>
                  </div>
                </div>

                {/* Password */}
                <div className="space-y-1.5">
                  <label htmlFor="register-password" className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Password</label>
                  <div className="relative">
                    <Lock className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'password' ? 'text-indigo-400' : 'text-zinc-500'}`} />
                    <input
                      id="register-password"
                      type={showPassword ? "text" : "password"}
                      value={formData.password}
                      onChange={(e) => update('password', e.target.value)}
                      onFocus={() => setFocusedField('password')}
                      onBlur={() => blur('password')}
                      className={`w-full bg-zinc-900/60 border ${errors.password && touched.password ? 'border-red-500/60' : 'border-zinc-800 focus:border-indigo-500 focus:ring-indigo-500/20'} rounded-xl py-3.5 pl-12 pr-12 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                      placeholder="Create a strong password"
                      autoComplete="new-password"
                      autoFocus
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

                  {/* Password Strength Meter */}
                  {formData.password && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      className="space-y-3 mt-3"
                    >
                      <div className="flex items-center gap-3">
                        <div className="flex-1 flex gap-1">
                          {[1, 2, 3, 4, 5].map(i => (
                            <div
                              key={i}
                              className={`h-1 rounded-full flex-1 transition-all duration-300 ${i <= passwordStrength.score ? passwordStrength.color : 'bg-zinc-800'}`}
                            />
                          ))}
                        </div>
                        <span className={`text-xs font-bold ${passwordStrength.score <= 1 ? 'text-red-400' :
                            passwordStrength.score <= 2 ? 'text-orange-400' :
                              passwordStrength.score <= 3 ? 'text-yellow-400' :
                                'text-green-400'
                          }`}>
                          {passwordStrength.label}
                        </span>
                      </div>

                      <div className="grid grid-cols-2 gap-1.5">
                        {passwordRequirements.map((req, i) => (
                          <PasswordRequirement key={i} met={req.met} label={req.label} />
                        ))}
                      </div>
                    </motion.div>
                  )}
                </div>

                {/* Confirm Password */}
                <div className="space-y-1.5">
                  <label htmlFor="register-confirm" className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Confirm Password</label>
                  <div className="relative">
                    <Lock className={`absolute left-4 top-1/2 -translate-y-1/2 w-[18px] h-[18px] transition-colors duration-200 ${focusedField === 'confirmPassword' ? 'text-indigo-400' : 'text-zinc-500'}`} />
                    <input
                      id="register-confirm"
                      type={showConfirm ? "text" : "password"}
                      value={formData.confirmPassword}
                      onChange={(e) => update('confirmPassword', e.target.value)}
                      onFocus={() => setFocusedField('confirmPassword')}
                      onBlur={() => blur('confirmPassword')}
                      className={`w-full bg-zinc-900/60 border ${errors.confirmPassword && touched.confirmPassword ? 'border-red-500/60' : 'border-zinc-800 focus:border-indigo-500 focus:ring-indigo-500/20'} rounded-xl py-3.5 pl-12 pr-12 text-white placeholder-zinc-600 outline-none focus:ring-2 transition-all text-sm font-medium`}
                      placeholder="Retype your password"
                      autoComplete="new-password"
                      disabled={loading}
                    />
                    <button
                      type="button"
                      onClick={() => setShowConfirm(!showConfirm)}
                      className="absolute right-4 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-zinc-300 transition-colors p-0.5"
                      tabIndex={-1}
                    >
                      {showConfirm ? <EyeOff className="w-[18px] h-[18px]" /> : <Eye className="w-[18px] h-[18px]" />}
                    </button>
                    {formData.confirmPassword && formData.password === formData.confirmPassword && (
                      <CheckCircle className="absolute right-12 top-1/2 -translate-y-1/2 w-4 h-4 text-green-400" />
                    )}
                  </div>
                  <AnimatePresence>
                    {errors.confirmPassword && touched.confirmPassword && (
                      <motion.p initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="text-red-400 text-xs ml-0.5 flex items-center gap-1 mt-1">
                        <AlertCircle className="w-3 h-3" /> {errors.confirmPassword}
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

                <button
                  type="submit"
                  disabled={loading || !canSubmit}
                  className={`w-full py-3.5 rounded-xl font-bold text-sm flex items-center justify-center gap-2 shadow-lg transition-all duration-300 ${loading || !canSubmit
                      ? 'bg-zinc-800 text-zinc-500 cursor-not-allowed'
                      : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white shadow-indigo-600/25 hover:shadow-indigo-500/40 active:scale-[0.98]'
                    }`}
                >
                  {loading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : (
                    <>
                      Create Account
                      <ArrowRight className="w-4 h-4" />
                    </>
                  )}
                </button>
              </motion.form>
            )}
          </AnimatePresence>

          {/* Footer */}
          <div className="mt-8 text-center">
            <p className="text-zinc-500 text-sm">
              Already have an account?{' '}
              <Link to="/login" className="text-indigo-400 hover:text-indigo-300 font-bold hover:underline transition-colors">
                Sign in
              </Link>
            </p>
          </div>

          {/* Security note */}
          <div className="mt-6 flex items-center justify-center gap-2 text-zinc-600 text-xs">
            <Fingerprint className="w-3.5 h-3.5" />
            <span>Your data is protected with end-to-end encryption</span>
          </div>
        </motion.div>
      </div>
    </div>
  );
}