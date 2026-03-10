import React, { useState, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Shield,
  Menu,
  X,
  LayoutDashboard,
  ScanSearch,
  FileText,
  Settings,
  LogOut,
  Home,
  Zap,
  Users,
  Phone,
  ChevronDown,
  Moon,
  Sun,
} from 'lucide-react';
import { useTheme } from 'next-themes';

export function Navbar() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const isLoggedIn = localStorage.getItem('isLoggedIn') === 'true';
  const userEmail = localStorage.getItem('userEmail') || '';

  // Track scroll for transparent → solid navbar transition
  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleLogout = async () => {
    try {
      const apiService = (await import('../services/api')).default;
      apiService.removeAuth();
    } catch (e) {
      // fallback manual cleanup
      localStorage.removeItem('isLoggedIn');
      localStorage.removeItem('userEmail');
      localStorage.removeItem('authToken');
      localStorage.removeItem('user');
    }
    navigate('/login');
  };

  // Smooth scroll to section for hash links
  const scrollToSection = (hash) => {
    setIsMobileMenuOpen(false);
    if (location.pathname !== '/') {
      // Navigate to home first, then scroll
      navigate('/');
      setTimeout(() => {
        const el = document.querySelector(hash);
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 100);
    } else {
      const el = document.querySelector(hash);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const publicNavLinks = [
    { to: '/', label: 'Home', icon: Home, type: 'link' },
    { hash: '#features', label: 'Features', icon: Zap, type: 'hash' },
    { hash: '#about', label: 'About', icon: Users, type: 'hash' },
    { hash: '#contact', label: 'Contact', icon: Phone, type: 'hash' },
  ];

  const protectedNavLinks = [
    { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, type: 'link' },
    { to: '/scan', label: 'Threat Scan', icon: ScanSearch, type: 'link' },
    { to: '/report', label: 'Reports', icon: FileText, type: 'link' },
    { to: '/settings', label: 'Settings', icon: Settings, type: 'link' },
  ];

  const navLinks = isLoggedIn ? protectedNavLinks : publicNavLinks;

  const isActive = (link) => {
    if (link.type === 'hash') {
      return location.hash === link.hash;
    }
    return location.pathname === link.to;
  };

  return (
    <nav className={`sticky top-0 z-50 transition-all duration-300 ${scrolled
      ? 'bg-slate-50 dark:bg-slate-50/90 dark:bg-zinc-950/90 backdrop-blur-xl border-b border-slate-200 dark:border-slate-200/80 dark:border-zinc-800/80 shadow-lg shadow-zinc-950/50'
      : 'bg-slate-50 dark:bg-slate-50/60 dark:bg-zinc-950/60 backdrop-blur-md border-b border-transparent'
      }`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-[72px]">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2.5 group flex-shrink-0">
            <div className="p-2 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 shadow-lg shadow-blue-500/15 group-hover:shadow-blue-500/25 group-hover:scale-105 transition-all duration-300">
              <Shield className="w-5 h-5 text-slate-900 dark:text-white" />
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-black text-slate-900 dark:text-white tracking-tight leading-tight">
                Phish<span className="text-blue-500">Guard</span>
              </span>
              <span className="text-[9px] font-bold uppercase tracking-[0.15em] text-slate-500 dark:text-zinc-500 leading-tight">AI Security</span>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden lg:flex items-center justify-center flex-1 ml-8">
            <div className="flex items-center gap-0.5 bg-white dark:bg-white/40 dark:bg-zinc-900/40 p-1 rounded-xl border border-slate-200 dark:border-slate-200/40 dark:border-zinc-800/40">
              {navLinks.map((link, idx) => {
                const active = isActive(link);
                if (link.type === 'hash') {
                  return (
                    <button
                      key={link.hash}
                      onClick={() => scrollToSection(link.hash)}
                      className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 ${active
                        ? 'bg-slate-100 dark:bg-slate-100/80 dark:bg-zinc-800/80 text-blue-400 shadow-sm'
                        : 'text-slate-600 dark:text-zinc-400 hover:text-slate-900 dark:text-white hover:bg-slate-100 dark:bg-slate-100/40 dark:bg-zinc-800/40'
                        }`}
                    >
                      <link.icon className={`w-4 h-4 ${active ? 'text-blue-400' : 'text-slate-500 dark:text-zinc-500'}`} />
                      {link.label}
                    </button>
                  );
                }
                return (
                  <Link
                    key={link.to}
                    to={link.to}
                    className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-all duration-200 ${active
                      ? 'bg-slate-100 dark:bg-slate-100/80 dark:bg-zinc-800/80 text-blue-400 shadow-sm'
                      : 'text-slate-600 dark:text-zinc-400 hover:text-slate-900 dark:text-white hover:bg-slate-100 dark:bg-slate-100/40 dark:bg-zinc-800/40'
                      }`}
                  >
                    <link.icon className={`w-4 h-4 ${active ? 'text-blue-400' : 'text-slate-500 dark:text-zinc-500'}`} />
                    {link.label}
                  </Link>
                );
              })}
            </div>
          </div>

          {/* Right Side Actions */}
          <div className="hidden lg:flex items-center gap-3 flex-shrink-0">
            {/* Dynamic Premium Theme Toggle */}
            {mounted && (
              <button
                onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
                className={`relative flex items-center w-16 h-8 rounded-full p-1 transition-colors duration-500 mr-2 ${theme === 'dark' ? 'bg-slate-100 dark:bg-zinc-800 border-[0.5px] border-slate-300 dark:border-zinc-700 shadow-inner' : 'bg-blue-100 border-[0.5px] border-blue-200 shadow-inner'
                  }`}
                aria-label="Toggle theme"
              >
                <div
                  className={`absolute w-6 h-6 rounded-full transition-transform duration-500 flex items-center justify-center z-10 ${theme === 'dark' ? 'translate-x-8 bg-slate-50 dark:bg-zinc-950 shadow-[0_0_10px_rgba(0,0,0,0.5)]' : 'translate-x-0 bg-white shadow-[0_0_10px_rgba(59,130,246,0.3)]'
                    }`}
                >
                  {theme === 'dark' ? <Moon className="w-3.5 h-3.5 text-blue-400" /> : <Sun className="w-3.5 h-3.5 text-amber-500" />}
                </div>
                <div className="flex justify-between w-full px-1.5 z-0">
                  <Sun className={`w-3.5 h-3.5 ${theme === 'dark' ? 'text-slate-400 dark:text-zinc-600' : 'opacity-0'}`} />
                  <Moon className={`w-3.5 h-3.5 ${theme !== 'dark' ? 'text-blue-300' : 'opacity-0'}`} />
                </div>
              </button>
            )}

            {isLoggedIn ? (
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-3 pl-3 border-l border-slate-200 dark:border-slate-200/60 dark:border-zinc-800/60">
                  <div className="flex flex-col items-end">
                    <span className="text-sm font-bold text-slate-900 dark:text-white leading-tight">{userEmail.split('@')[0] || 'User'}</span>
                    <span className="text-[10px] text-slate-500 dark:text-zinc-500 font-medium leading-tight">Member</span>
                  </div>
                  <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500/20 to-indigo-500/20 border border-slate-300 dark:border-zinc-700/50 flex items-center justify-center text-blue-400 font-bold text-sm">
                    {(userEmail[0] || 'U').toUpperCase()}
                  </div>
                </div>
                <button
                  onClick={handleLogout}
                  className="p-2 rounded-lg text-slate-500 dark:text-zinc-500 hover:text-red-400 hover:bg-red-500/10 transition-all"
                  title="Sign out"
                >
                  <LogOut className="w-4.5 h-4.5" />
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-2.5">
                <Link to="/login">
                  <span className="text-sm font-semibold text-slate-600 dark:text-zinc-400 hover:text-slate-900 dark:text-white px-3 py-2 rounded-lg hover:bg-slate-100 dark:bg-slate-100/60 dark:bg-zinc-800/60 transition-all cursor-pointer">Sign In</span>
                </Link>
                <Link to="/register">
                  <button className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 text-slate-900 dark:text-white text-sm font-bold shadow-lg shadow-blue-600/15 hover:shadow-blue-500/25 hover:-translate-y-0.5 transition-all duration-300">
                    Get Started
                  </button>
                </Link>
              </div>
            )}
          </div>

          {/* Mobile Actions */}
          <div className="lg:hidden flex items-center gap-2">
            {mounted && (
              <button
                onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
                className={`relative flex items-center w-14 h-7 rounded-full p-1 transition-colors duration-500 ${theme === 'dark' ? 'bg-slate-100 dark:bg-zinc-800 border-[0.5px] border-slate-300 dark:border-zinc-700' : 'bg-blue-100 border-[0.5px] border-blue-200'}`}
              >
                <div className={`absolute w-5 h-5 rounded-full transition-transform duration-500 flex items-center justify-center z-10 ${theme === 'dark' ? 'translate-x-7 bg-slate-50 dark:bg-zinc-950' : 'translate-x-0 bg-white'}`}>
                  {theme === 'dark' ? <Moon className="w-3 h-3 text-blue-400" /> : <Sun className="w-3 h-3 text-amber-500" />}
                </div>
              </button>
            )}
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 rounded-lg text-slate-600 dark:text-zinc-400 hover:bg-slate-100 dark:bg-slate-100/60 dark:bg-zinc-800/60 transition-colors ml-2"
            >
              {isMobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      <AnimatePresence>
        {isMobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="lg:hidden border-t border-slate-200 dark:border-slate-200/60 dark:border-zinc-800/60 bg-slate-50 dark:bg-slate-50/95 dark:bg-zinc-950/95 backdrop-blur-xl shadow-2xl"
          >
            <div className="px-4 py-5 space-y-3">
              <div className="space-y-1">
                {navLinks.map((link) => {
                  const active = isActive(link);
                  if (link.type === 'hash') {
                    return (
                      <button
                        key={link.hash}
                        onClick={() => scrollToSection(link.hash)}
                        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-bold transition-all ${active
                          ? 'bg-blue-500/10 text-blue-400'
                          : 'text-slate-600 dark:text-zinc-400 hover:text-slate-900 dark:text-white hover:bg-slate-100 dark:bg-slate-100/60 dark:bg-zinc-800/60'
                          }`}
                      >
                        <link.icon className="w-5 h-5" />
                        {link.label}
                      </button>
                    );
                  }
                  return (
                    <Link
                      key={link.to}
                      to={link.to}
                      onClick={() => setIsMobileMenuOpen(false)}
                      className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-bold transition-all ${active
                        ? 'bg-blue-500/10 text-blue-400'
                        : 'text-slate-600 dark:text-zinc-400 hover:text-slate-900 dark:text-white hover:bg-slate-100 dark:bg-slate-100/60 dark:bg-zinc-800/60'
                        }`}
                    >
                      <link.icon className="w-5 h-5" />
                      {link.label}
                    </Link>
                  );
                })}
              </div>

              <div className="pt-3 border-t border-slate-200 dark:border-slate-200/60 dark:border-zinc-800/60 space-y-2">
                {isLoggedIn ? (
                  <button
                    onClick={() => { handleLogout(); setIsMobileMenuOpen(false); }}
                    className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-red-400 bg-red-500/10 hover:bg-red-500/15 transition font-semibold text-sm"
                  >
                    <LogOut className="w-5 h-5" />
                    Sign Out
                  </button>
                ) : (
                  <div className="grid grid-cols-2 gap-2.5">
                    <Link to="/login" onClick={() => setIsMobileMenuOpen(false)}>
                      <button className="w-full py-3 rounded-xl border border-slate-300 dark:border-zinc-700/80 font-bold text-slate-700 dark:text-zinc-300 hover:bg-slate-100 dark:bg-zinc-800 transition text-sm">
                        Sign In
                      </button>
                    </Link>
                    <Link to="/register" onClick={() => setIsMobileMenuOpen(false)}>
                      <button className="w-full py-3 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 text-slate-900 dark:text-white font-bold shadow-lg shadow-blue-900/20 hover:from-blue-500 hover:to-indigo-500 transition text-sm">
                        Get Started
                      </button>
                    </Link>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </nav>
  );
}

export default Navbar;