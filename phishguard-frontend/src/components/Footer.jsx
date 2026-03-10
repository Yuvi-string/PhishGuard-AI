import React from 'react';
import { Link } from 'react-router-dom';
import { Shield, Github, Twitter, Linkedin, ExternalLink } from 'lucide-react';

export function Footer() {
  return (
    <footer className="bg-zinc-900 border-t border-zinc-800 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col md:flex-row justify-between items-center gap-6">

          {/* Brand & Copyright */}
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-blue-900/20 rounded-lg">
              <Shield className="w-5 h-5 text-blue-400" />
            </div>
            <div>
              <span className="font-bold text-white text-sm">PhishGuard AI</span>
              <p className="text-xs text-slate-500">© 2026 CodeVirusSecurity</p>
            </div>
          </div>

          {/* Links */}
          <div className="flex flex-wrap justify-center gap-6 text-sm font-medium text-slate-400">
            <a href="#" className="hover:text-blue-400 transition-colors">Privacy Policy</a>
            <a href="#" className="hover:text-blue-400 transition-colors">Terms of Service</a>
            <a href="#" className="hover:text-blue-400 transition-colors">Security</a>
            <a href="#" className="hover:text-blue-400 transition-colors">Support</a>
          </div>

          {/* Socials */}
          <div className="flex gap-4">
            <a href="#" className="text-slate-500 hover:text-blue-400 transition-colors"><Twitter className="w-4 h-4" /></a>
            <a href="#" className="text-slate-500 hover:text-blue-400 transition-colors"><Github className="w-4 h-4" /></a>
            <a href="#" className="text-slate-500 hover:text-blue-400 transition-colors"><Linkedin className="w-4 h-4" /></a>
          </div>
        </div>
      </div>
    </footer>
  );
}

export default Footer;