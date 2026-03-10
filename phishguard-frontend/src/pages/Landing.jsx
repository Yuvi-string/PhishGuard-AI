import React, { useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import { motion, useInView } from 'framer-motion';
import {
  Shield, Zap, Brain, Lock, Search, CheckCircle, ArrowRight, Globe, Mail,
  Activity, Server, Code, Users, Target, BarChart3, Clock, Send,
  MapPin, Phone, MessageSquare, Github, Linkedin, Twitter, Heart,
  ChevronRight, Play, Sparkles, Eye, FileText, ShieldCheck, AlertTriangle
} from 'lucide-react';

// ─── Animated Section Entry ───
const FadeInSection = ({ children, className = '', delay = 0 }) => {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-60px" });
  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 40 }}
      animate={isInView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay, ease: "easeOut" }}
      className={className}
    >
      {children}
    </motion.div>
  );
};

// ─── Feature Card ───
function FeatureCard({ icon: Icon, title, desc, color, index }) {
  const colors = {
    blue: 'from-blue-500/20 to-blue-600/5 border-blue-500/20 hover:border-blue-400/40',
    indigo: 'from-indigo-500/20 to-indigo-600/5 border-indigo-500/20 hover:border-indigo-400/40',
    purple: 'from-purple-500/20 to-purple-600/5 border-purple-500/20 hover:border-purple-400/40',
    green: 'from-emerald-500/20 to-emerald-600/5 border-emerald-500/20 hover:border-emerald-400/40',
    orange: 'from-amber-500/20 to-amber-600/5 border-amber-500/20 hover:border-amber-400/40',
    red: 'from-rose-500/20 to-rose-600/5 border-rose-500/20 hover:border-rose-400/40',
  };
  const iconColors = {
    blue: 'text-blue-400', indigo: 'text-indigo-400', purple: 'text-purple-400',
    green: 'text-emerald-400', orange: 'text-amber-400', red: 'text-rose-400',
  };

  return (
    <FadeInSection delay={index * 0.1}>
      <div className={`group relative bg-gradient-to-b ${colors[color]} border rounded-2xl p-7 hover:-translate-y-1 transition-all duration-300 cursor-default h-full`}>
        <div className={`w-12 h-12 rounded-xl bg-zinc-900/80 border border-zinc-700/50 flex items-center justify-center mb-5 group-hover:scale-110 transition-transform duration-300 ${iconColors[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <h3 className="text-lg font-bold text-white mb-2">{title}</h3>
        <p className="text-sm text-zinc-400 leading-relaxed">{desc}</p>
      </div>
    </FadeInSection>
  );
}

// ─── Step Component ───
function StepItem({ num, title, desc, icon: Icon }) {
  return (
    <div className="flex gap-5 group">
      <div className="flex-shrink-0 w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center group-hover:bg-blue-500/20 transition-colors">
        <Icon className="w-5 h-5 text-blue-400" />
      </div>
      <div>
        <div className="flex items-center gap-2 mb-1">
          <span className="text-xs font-bold text-blue-400/60 uppercase tracking-wider">Step {num}</span>
        </div>
        <h4 className="text-lg font-bold text-white mb-1">{title}</h4>
        <p className="text-sm text-zinc-400 leading-relaxed">{desc}</p>
      </div>
    </div>
  );
}

// ─── Stat Counter ───
function StatCard({ icon: Icon, value, label }) {
  return (
    <div className="flex flex-col items-center text-center group">
      <div className="p-3 rounded-xl bg-blue-500/10 border border-blue-500/10 mb-3 group-hover:scale-110 group-hover:bg-blue-500/15 transition-all duration-300">
        <Icon className="w-5 h-5 text-blue-400" />
      </div>
      <p className="text-3xl font-black text-white tracking-tight">{value}</p>
      <p className="text-xs font-bold text-zinc-500 uppercase tracking-wider mt-1">{label}</p>
    </div>
  );
}

// ─── Team Member ───
function TeamMember({ name, role, initial }) {
  return (
    <div className="text-center group">
      <div className="w-20 h-20 mx-auto rounded-2xl bg-gradient-to-br from-blue-500/20 to-indigo-500/20 border border-zinc-700/50 flex items-center justify-center mb-4 group-hover:scale-105 group-hover:border-blue-500/30 transition-all duration-300">
        <span className="text-2xl font-black text-blue-400">{initial}</span>
      </div>
      <h4 className="font-bold text-white text-sm">{name}</h4>
      <p className="text-xs text-zinc-500 mt-0.5">{role}</p>
    </div>
  );
}


export default function Landing() {
  const [contactForm, setContactForm] = useState({ name: '', email: '', message: '' });
  const [contactSent, setContactSent] = useState(false);
  const [contactLoading, setContactLoading] = useState(false);

  const handleContactSubmit = (e) => {
    e.preventDefault();
    setContactLoading(true);
    // Simulate sending
    setTimeout(() => {
      setContactSent(true);
      setContactLoading(false);
      setContactForm({ name: '', email: '', message: '' });
      setTimeout(() => setContactSent(false), 4000);
    }, 1000);
  };

  return (
    <div className="min-h-screen bg-zinc-950 font-sans selection:bg-blue-900/60 selection:text-blue-100">

      {/* ══════════════════════════════════════════════════════════
          HERO SECTION (#home)
      ══════════════════════════════════════════════════════════ */}
      <section id="home" className="relative pt-28 pb-16 lg:pt-40 lg:pb-28 overflow-hidden">
        {/* Background layers */}
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-[-15%] right-[-8%] w-[45%] h-[45%] bg-blue-600/15 rounded-full blur-[140px]" />
          <div className="absolute bottom-[-10%] left-[-8%] w-[35%] h-[35%] bg-indigo-500/10 rounded-full blur-[120px]" />
          <div className="absolute top-[35%] left-[25%] w-[15%] h-[15%] bg-purple-600/10 rounded-full blur-[80px]" />
          {/* Grid pattern */}
          <div className="absolute inset-0 opacity-[0.03]"
            style={{ backgroundImage: 'linear-gradient(rgba(255,255,255,.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.1) 1px, transparent 1px)', backgroundSize: '60px 60px' }}
          />
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="text-center max-w-4xl mx-auto">
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
              {/* Badge */}
              <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-full bg-blue-500/8 border border-blue-500/15 text-blue-400 text-sm font-semibold mb-8 backdrop-blur-sm">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75" />
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-400" />
                </span>
                AI-Powered Threat Detection — v2.0
              </div>

              {/* Headline */}
              <h1 className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-black text-white tracking-tight mb-6 leading-[1.1]">
                Stop Phishing Attacks{' '}
                <span className="bg-gradient-to-r from-blue-400 via-indigo-400 to-purple-400 bg-clip-text text-transparent">Before They Strike</span>
              </h1>

              <p className="text-lg md:text-xl text-zinc-400 max-w-2xl mx-auto mb-10 leading-relaxed">
                PhishGuard uses advanced machine learning to analyze URLs, emails, and headers in real-time — protecting you from zero-day phishing attacks with 98.5% accuracy.
              </p>

              {/* CTA Buttons */}
              <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                <Link to="/register">
                  <button className="w-full sm:w-auto px-8 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold text-base shadow-xl shadow-blue-600/20 hover:shadow-blue-500/30 hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 group">
                    Start Free — No Card Required
                    <ArrowRight className="w-5 h-5 group-hover:translate-x-0.5 transition-transform" />
                  </button>
                </Link>
                <Link to="/login">
                  <button className="w-full sm:w-auto px-8 py-4 bg-zinc-900/80 text-zinc-200 border border-zinc-700/80 rounded-xl font-bold text-base hover:bg-zinc-800 hover:border-zinc-600 transition-all flex items-center justify-center gap-2">
                    <Lock className="w-4 h-4" /> Sign In
                  </button>
                </Link>
              </div>
            </motion.div>

            {/* Trust Badges */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5, duration: 0.6 }}
              className="mt-14 flex flex-wrap items-center justify-center gap-6"
            >
              {[
                { icon: ShieldCheck, text: 'SOC2 Compliant' },
                { icon: Lock, text: '256-bit Encryption' },
                { icon: Globe, text: 'GDPR Ready' },
                { icon: Zap, text: '<50ms Response' },
              ].map(({ icon: Icon, text }, i) => (
                <div key={i} className="flex items-center gap-2 text-xs font-semibold text-zinc-500 bg-zinc-900/50 px-3 py-1.5 rounded-full border border-zinc-800/50">
                  <Icon className="w-3.5 h-3.5 text-zinc-400" /> {text}
                </div>
              ))}
            </motion.div>
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          STATS BAR
      ══════════════════════════════════════════════════════════ */}
      <section className="py-12 bg-zinc-900/50 border-y border-zinc-800/60">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
            <StatCard icon={Shield} value="1.2M+" label="Threats Blocked" />
            <StatCard icon={Activity} value="99.9%" label="Uptime" />
            <StatCard icon={Users} value="50K+" label="Active Users" />
            <StatCard icon={Zap} value="<50ms" label="Response Time" />
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          FEATURES SECTION (#features)
      ══════════════════════════════════════════════════════════ */}
      <section id="features" className="py-24 relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <FadeInSection>
            <div className="text-center max-w-3xl mx-auto mb-16">
              <span className="inline-block text-blue-400 font-bold tracking-wide uppercase text-xs mb-3 bg-blue-500/8 px-3 py-1 rounded-full border border-blue-500/15">Core Technology</span>
              <h2 className="text-3xl md:text-4xl font-black text-white mb-4 tracking-tight">Advanced Defense Capabilities</h2>
              <p className="text-zinc-400 text-lg leading-relaxed">
                Our multi-layered detection engine uses heuristic analysis, machine learning, and real-time threat intelligence to keep you safe.
              </p>
            </div>
          </FadeInSection>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            <FeatureCard index={0} icon={Brain} title="AI-Powered Heuristics" desc="Our ML models analyze context, sentiment, and structural anomalies to catch zero-day phishing attacks that blacklists miss." color="blue" />
            <FeatureCard index={1} icon={Search} title="Deep Header Inspection" desc="SPF, DKIM, DMARC analysis combined with Reply-To mismatch detection to identify sophisticated email spoofing." color="indigo" />
            <FeatureCard index={2} icon={Globe} title="Real-Time URL Scanning" desc="Suspicious links analyzed for redirect chains, homograph attacks, brand impersonation, and malicious payloads." color="purple" />
            <FeatureCard index={3} icon={Mail} title=".EML File Analysis" desc="Upload raw email files for comprehensive breakdown of attachments, headers, hidden pixels, and embedded URLs." color="green" />
            <FeatureCard index={4} icon={BarChart3} title="Detailed Reports" desc="Every scan generates a comprehensive risk assessment with confidence scores, detected patterns, and evidence." color="orange" />
            <FeatureCard index={5} icon={Code} title="Open Source Core" desc="Built on transparent, community-audited security principles with a RESTful API for seamless SOC integration." color="red" />
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          HOW IT WORKS
      ══════════════════════════════════════════════════════════ */}
      <section className="py-24 bg-zinc-900/30 relative overflow-hidden">
        <div className="absolute inset-0 opacity-[0.03]" style={{ backgroundImage: 'radial-gradient(#6b7280 1px, transparent 1px)', backgroundSize: '24px 24px' }} />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="flex flex-col lg:flex-row items-center gap-16">
            <FadeInSection className="lg:w-1/2">
              <div>
                <span className="inline-block text-blue-400 font-bold tracking-wide uppercase text-xs mb-3 bg-blue-500/8 px-3 py-1 rounded-full border border-blue-500/15">How It Works</span>
                <h2 className="text-3xl md:text-4xl font-black text-white mb-4 tracking-tight">Security in 3 Simple Steps</h2>
                <p className="text-zinc-400 text-lg mb-10 leading-relaxed">
                  Enterprise-grade security simplified into a workflow anyone can use. No complex setup, no expertise required.
                </p>
                <div className="space-y-7">
                  <StepItem num="01" icon={Target} title="Submit Your Target" desc="Paste a suspicious URL, upload a raw .eml file, or enter email content directly into the scanner." />
                  <StepItem num="02" icon={Eye} title="Instant Analysis" desc="Our AI engine decomposes the threat — checking domain reputation, URL structure, content patterns, and headers." />
                  <StepItem num="03" icon={FileText} title="Get Your Report" desc="Receive a detailed risk assessment with a clear verdict, confidence score, and actionable technical evidence." />
                </div>
              </div>
            </FadeInSection>

            <FadeInSection delay={0.2} className="lg:w-1/2">
              <div className="relative">
                <div className="absolute inset-0 bg-blue-500/10 blur-[80px] rounded-full" />
                <div className="relative bg-zinc-900 border border-zinc-800 rounded-2xl p-6 shadow-2xl">
                  <div className="flex items-center gap-2 mb-4 border-b border-zinc-800 pb-3">
                    <div className="w-3 h-3 rounded-full bg-red-500/80" />
                    <div className="w-3 h-3 rounded-full bg-yellow-500/80" />
                    <div className="w-3 h-3 rounded-full bg-green-500/80" />
                    <div className="ml-auto text-[11px] text-zinc-600 font-mono">phishguard_scan.log</div>
                  </div>
                  <div className="space-y-1.5 font-mono text-[13px]">
                    <div className="text-green-400">$ phishguard scan --url "paypal-secure-login.xyz/verify"</div>
                    <div className="text-zinc-500">───────────────────────────────────────</div>
                    <div className="text-zinc-300">[+] Initializing PhishGuard engine v2.0...</div>
                    <div className="text-zinc-300">[+] Parsing URL structure... <span className="text-green-400">OK</span></div>
                    <div className="text-zinc-300">[+] Extracting domain: <span className="text-blue-400">paypal-secure-login.xyz</span></div>
                    <div className="text-zinc-300">[+] Checking SSL certificate... <span className="text-yellow-400">VALID</span></div>
                    <div className="text-zinc-300">[+] Running ML model prediction...</div>
                    <div className="text-red-400">[!] ALERT: Brand impersonation — "paypal" (real: paypal.com)</div>
                    <div className="text-red-400">[!] ALERT: Suspicious TLD detected (.xyz)</div>
                    <div className="text-red-400">[!] ALERT: Suspicious domain keywords (secure, login)</div>
                    <div className="text-red-400">[!] ALERT: Multiple hyphens in domain (2)</div>
                    <div className="text-zinc-500">───────────────────────────────────────</div>
                    <div className="text-red-500 font-bold">VERDICT: PHISHING (Confidence: 99.0%)</div>
                    <div className="text-red-400">Risk Level: <span className="text-red-500 font-bold">CRITICAL</span></div>
                    <div className="text-zinc-500 text-xs mt-1">5 threat indicators found • Scan completed in 47ms</div>
                  </div>
                </div>
              </div>
            </FadeInSection>
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          ABOUT US SECTION (#about)
      ══════════════════════════════════════════════════════════ */}
      <section id="about" className="py-24 relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col lg:flex-row items-center gap-16">
            {/* Left: Story */}
            <FadeInSection className="lg:w-1/2">
              <div>
                <span className="inline-block text-blue-400 font-bold tracking-wide uppercase text-xs mb-3 bg-blue-500/8 px-3 py-1 rounded-full border border-blue-500/15">About Us</span>
                <h2 className="text-3xl md:text-4xl font-black text-white mb-4 tracking-tight">Built by Security Researchers, for Everyone</h2>
                <p className="text-zinc-400 text-lg leading-relaxed mb-6">
                  PhishGuard AI was born out of frustration with legacy email security tools that fail against modern, AI-crafted phishing attacks. Our team of cybersecurity researchers and ML engineers built a detection engine that stays ahead of evolving threats.
                </p>
                <p className="text-zinc-400 leading-relaxed mb-8">
                  We believe powerful security tools shouldn't be locked behind enterprise paywalls. That's why PhishGuard is free for individuals and open-source at its core. Our mission is simple: <span className="text-white font-semibold">make the internet safer for everyone.</span>
                </p>
                <div className="grid grid-cols-3 gap-6">
                  {[
                    { value: '2024', label: 'Founded' },
                    { value: '98.5%', label: 'Accuracy' },
                    { value: '50K+', label: 'Users Protected' },
                  ].map(({ value, label }, i) => (
                    <div key={i} className="text-center">
                      <p className="text-2xl font-black text-white">{value}</p>
                      <p className="text-xs text-zinc-500 font-bold uppercase tracking-wider mt-1">{label}</p>
                    </div>
                  ))}
                </div>
              </div>
            </FadeInSection>

            {/* Right: Team */}
            <FadeInSection delay={0.2} className="lg:w-1/2">
              <div className="bg-zinc-900/50 border border-zinc-800/60 rounded-2xl p-8">
                <h3 className="text-xl font-bold text-white mb-6 text-center">Our Team</h3>
                <div className="grid grid-cols-3 gap-6">
                  <TeamMember name="CodeVirus" initial="CV" role="Founder & Lead Dev" />
                  <TeamMember name="Alex Chen" initial="AC" role="ML Engineer" />
                  <TeamMember name="Priya Sharma" initial="PS" role="Security Researcher" />
                  <TeamMember name="Marcus Kim" initial="MK" role="Backend Engineer" />
                  <TeamMember name="Sarah Lopez" initial="SL" role="Frontend Engineer" />
                  <TeamMember name="Open Source" initial="+" role="Contributors" />
                </div>
                <div className="mt-6 text-center">
                  <p className="text-sm text-zinc-500">
                    We're a distributed team passionate about cybersecurity and open-source.
                  </p>
                </div>
              </div>
            </FadeInSection>
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          CONTACT US SECTION (#contact)
      ══════════════════════════════════════════════════════════ */}
      <section id="contact" className="py-24 bg-zinc-900/30 relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col lg:flex-row gap-16">
            {/* Left: Info */}
            <FadeInSection className="lg:w-2/5">
              <div>
                <span className="inline-block text-blue-400 font-bold tracking-wide uppercase text-xs mb-3 bg-blue-500/8 px-3 py-1 rounded-full border border-blue-500/15">Contact Us</span>
                <h2 className="text-3xl md:text-4xl font-black text-white mb-4 tracking-tight">Get in Touch</h2>
                <p className="text-zinc-400 text-lg leading-relaxed mb-10">
                  Have a question, feature request, or security concern? We'd love to hear from you.
                </p>

                <div className="space-y-6">
                  {[
                    { icon: Mail, label: 'Email', value: 'support@phishguardai.com', href: 'mailto:support@phishguardai.com' },
                    { icon: MapPin, label: 'Location', value: 'Remote — Global Team' },
                    { icon: Clock, label: 'Response Time', value: 'Within 24 hours' },
                  ].map(({ icon: Icon, label, value, href }, i) => (
                    <div key={i} className="flex items-start gap-4">
                      <div className="p-2.5 rounded-xl bg-blue-500/8 border border-blue-500/10 flex-shrink-0">
                        <Icon className="w-5 h-5 text-blue-400" />
                      </div>
                      <div>
                        <p className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-0.5">{label}</p>
                        {href ? (
                          <a href={href} className="text-white font-medium hover:text-blue-400 transition-colors">{value}</a>
                        ) : (
                          <p className="text-white font-medium">{value}</p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>

                {/* Social links */}
                <div className="mt-10">
                  <p className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-3">Follow Us</p>
                  <div className="flex gap-3">
                    {[
                      { icon: Github, href: '#', label: 'GitHub' },
                      { icon: Twitter, href: '#', label: 'Twitter' },
                      { icon: Linkedin, href: '#', label: 'LinkedIn' },
                    ].map(({ icon: Icon, href, label }, i) => (
                      <a key={i} href={href} aria-label={label} className="w-10 h-10 rounded-xl bg-zinc-800/80 border border-zinc-700/50 flex items-center justify-center text-zinc-400 hover:text-blue-400 hover:border-blue-500/30 hover:bg-blue-500/10 transition-all duration-300">
                        <Icon className="w-4.5 h-4.5" />
                      </a>
                    ))}
                  </div>
                </div>
              </div>
            </FadeInSection>

            {/* Right: Contact Form */}
            <FadeInSection delay={0.15} className="lg:w-3/5">
              <div className="bg-zinc-900/60 border border-zinc-800/60 rounded-2xl p-8">
                <h3 className="text-xl font-bold text-white mb-6">Send us a message</h3>
                <form onSubmit={handleContactSubmit} className="space-y-5">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
                    <div className="space-y-1.5">
                      <label className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Your Name</label>
                      <input
                        type="text"
                        required
                        value={contactForm.name}
                        onChange={(e) => setContactForm(f => ({ ...f, name: e.target.value }))}
                        placeholder="John Doe"
                        className="w-full bg-zinc-950/50 border border-zinc-800 rounded-xl py-3 px-4 text-white placeholder-zinc-600 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all text-sm font-medium"
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Email Address</label>
                      <input
                        type="email"
                        required
                        value={contactForm.email}
                        onChange={(e) => setContactForm(f => ({ ...f, email: e.target.value }))}
                        placeholder="you@example.com"
                        className="w-full bg-zinc-950/50 border border-zinc-800 rounded-xl py-3 px-4 text-white placeholder-zinc-600 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all text-sm font-medium"
                      />
                    </div>
                  </div>
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-zinc-400 uppercase tracking-wider ml-0.5">Message</label>
                    <textarea
                      required
                      rows={5}
                      value={contactForm.message}
                      onChange={(e) => setContactForm(f => ({ ...f, message: e.target.value }))}
                      placeholder="Tell us how we can help..."
                      className="w-full bg-zinc-950/50 border border-zinc-800 rounded-xl py-3 px-4 text-white placeholder-zinc-600 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all text-sm font-medium resize-none"
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-zinc-600">We'll respond within 24 hours.</p>
                    <button
                      type="submit"
                      disabled={contactLoading}
                      className="px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-bold rounded-xl shadow-lg shadow-blue-600/20 transition-all flex items-center gap-2 text-sm disabled:opacity-60"
                    >
                      {contactLoading ? (
                        <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      ) : contactSent ? (
                        <><CheckCircle className="w-4 h-4" /> Sent!</>
                      ) : (
                        <><Send className="w-4 h-4" /> Send Message</>
                      )}
                    </button>
                  </div>
                </form>
              </div>
            </FadeInSection>
          </div>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          CTA BANNER
      ══════════════════════════════════════════════════════════ */}
      <section className="py-20 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/5 via-indigo-600/5 to-purple-600/5" />
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
          <FadeInSection>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/8 border border-blue-500/15 text-blue-400 text-xs font-semibold mb-6">
              <Sparkles className="w-3.5 h-3.5" /> Free Forever for Individuals
            </div>
            <h2 className="text-3xl md:text-4xl font-black text-white mb-4 tracking-tight">Ready to secure your inbox?</h2>
            <p className="text-lg text-zinc-400 mb-8 max-w-xl mx-auto leading-relaxed">
              Join 50,000+ users who trust PhishGuard for daily threat analysis. Setup takes less than 30 seconds.
            </p>
            <Link to="/register">
              <button className="px-8 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold text-base shadow-xl shadow-blue-600/20 hover:shadow-blue-500/30 hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 mx-auto group">
                Create Free Account
                <ArrowRight className="w-5 h-5 group-hover:translate-x-0.5 transition-transform" />
              </button>
            </Link>
          </FadeInSection>
        </div>
      </section>

      {/* ══════════════════════════════════════════════════════════
          FOOTER
      ══════════════════════════════════════════════════════════ */}
      <footer className="bg-zinc-900/60 border-t border-zinc-800/60 pt-16 pb-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-10 mb-12">
            {/* Brand */}
            <div className="col-span-2 md:col-span-1">
              <div className="flex items-center gap-2.5 mb-4">
                <div className="p-2 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 shadow-lg shadow-blue-500/15">
                  <Shield className="w-5 h-5 text-white" />
                </div>
                <span className="font-black text-white text-lg">PhishGuard<span className="text-blue-400">AI</span></span>
              </div>
              <p className="text-sm text-zinc-500 leading-relaxed mb-4">AI-powered phishing detection that protects you from evolving cyber threats.</p>
              <div className="flex gap-3">
                {[Github, Twitter, Linkedin].map((Icon, i) => (
                  <a key={i} href="#" className="w-8 h-8 rounded-lg bg-zinc-800/80 border border-zinc-700/40 flex items-center justify-center text-zinc-500 hover:text-blue-400 hover:border-blue-500/20 transition-all">
                    <Icon className="w-3.5 h-3.5" />
                  </a>
                ))}
              </div>
            </div>

            {/* Links columns */}
            <div>
              <h4 className="font-bold text-white text-sm mb-4">Product</h4>
              <ul className="space-y-2.5 text-sm text-zinc-400">
                <li><a href="#features" className="hover:text-blue-400 transition-colors">Features</a></li>
                <li><Link to="/scan" className="hover:text-blue-400 transition-colors">URL Scanner</Link></li>
                <li><Link to="/scan" className="hover:text-blue-400 transition-colors">Email Scanner</Link></li>
                <li><Link to="/report" className="hover:text-blue-400 transition-colors">Reports</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold text-white text-sm mb-4">Company</h4>
              <ul className="space-y-2.5 text-sm text-zinc-400">
                <li><a href="#about" className="hover:text-blue-400 transition-colors">About Us</a></li>
                <li><a href="#contact" className="hover:text-blue-400 transition-colors">Contact</a></li>
                <li><a href="#" className="hover:text-blue-400 transition-colors">Privacy Policy</a></li>
                <li><a href="#" className="hover:text-blue-400 transition-colors">Terms of Service</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold text-white text-sm mb-4">Resources</h4>
              <ul className="space-y-2.5 text-sm text-zinc-400">
                <li><a href="#" className="hover:text-blue-400 transition-colors">Documentation</a></li>
                <li><a href="#" className="hover:text-blue-400 transition-colors">API Reference</a></li>
                <li><a href="#" className="hover:text-blue-400 transition-colors">Blog</a></li>
                <li><a href="#" className="hover:text-blue-400 transition-colors">Community</a></li>
              </ul>
            </div>
          </div>

          <div className="border-t border-zinc-800/60 pt-8 flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-sm text-zinc-600">© 2026 CodeVirusSecurity. All rights reserved.</p>
            <p className="text-sm text-zinc-600 flex items-center gap-1.5">
              Built with <Heart className="w-3.5 h-3.5 text-red-500/60" /> for a safer internet
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}