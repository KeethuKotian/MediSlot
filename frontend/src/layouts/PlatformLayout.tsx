import React, { useState } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { ShieldAlert, Building2, LayoutDashboard, LogOut, CheckCircle, Menu, X } from 'lucide-react';

export const PlatformLayout: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const handleLogout = () => {
    localStorage.removeItem('medislot_platform_token');
    localStorage.removeItem('medislot_platform_user');
    navigate('/platform/login');
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-900 text-slate-100">
      {/* Top Header */}
      <header className="h-16 bg-slate-950 border-b border-slate-800 px-4 sm:px-6 flex items-center justify-between sticky top-0 z-30">
        <div className="flex items-center gap-4 sm:gap-6">
          <Link to="/platform/dashboard" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-500 text-white flex items-center justify-center font-bold">
              <ShieldAlert className="w-5 h-5 stroke-[2.5]" />
            </div>
            <div>
              <span className="text-base font-extrabold text-white">MediSlot</span>
              <span className="text-[10px] text-indigo-400 font-bold ml-1.5 uppercase tracking-wider">Platform</span>
            </div>
          </Link>

          <nav className="hidden sm:flex items-center gap-2">
            <Link
              to="/platform/dashboard"
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition ${
                location.pathname === '/platform/dashboard' ? 'bg-slate-800 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              Platform Overview
            </Link>
            <Link
              to="/platform/clinics"
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition ${
                location.pathname === '/platform/clinics' ? 'bg-slate-800 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              Manage Clinics
            </Link>
          </nav>
        </div>

        <div className="flex items-center gap-2 sm:gap-4">
          <Link to="/" className="text-xs text-slate-400 hover:text-white transition hidden xs:inline">
            Public Website →
          </Link>
          <button
            onClick={handleLogout}
            className="p-1.5 text-slate-400 hover:text-rose-400 rounded transition"
            title="Sign out of platform console"
          >
            <LogOut className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            className="sm:hidden p-1.5 text-slate-400 hover:text-white rounded"
          >
            {isMobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </header>

      {/* Mobile nav bar dropdown */}
      {isMobileMenuOpen && (
        <div className="sm:hidden bg-slate-950 border-b border-slate-800 px-4 py-3 flex flex-col gap-2">
          <Link
            to="/platform/dashboard"
            onClick={() => setIsMobileMenuOpen(false)}
            className={`px-3 py-2 rounded-lg text-xs font-bold transition ${
              location.pathname === '/platform/dashboard' ? 'bg-slate-800 text-white' : 'text-slate-400'
            }`}
          >
            Platform Overview
          </Link>
          <Link
            to="/platform/clinics"
            onClick={() => setIsMobileMenuOpen(false)}
            className={`px-3 py-2 rounded-lg text-xs font-bold transition ${
              location.pathname === '/platform/clinics' ? 'bg-slate-800 text-white' : 'text-slate-400'
            }`}
          >
            Manage Clinics
          </Link>
          <Link
            to="/"
            onClick={() => setIsMobileMenuOpen(false)}
            className="px-3 py-2 text-xs text-indigo-400 font-bold"
          >
            Public Website →
          </Link>
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 p-4 sm:p-6 max-w-7xl mx-auto w-full">
        <Outlet />
      </main>
    </div>
  );
};
