import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, Users, CreditCard, Brain, MessageSquare,
  Heart, Clock, User, Settings, LogOut, Menu, X, Sun, Moon,
  Shield,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const navigation = [
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Borrowers', path: '/borrowers', icon: Users },
  { name: 'Loans', path: '/loans', icon: CreditCard },
  { name: 'Settlement AI', path: '/settlement', icon: Brain },
  { name: 'Negotiation', path: '/negotiation', icon: MessageSquare },
  { name: 'Financial Health', path: '/financial', icon: Heart },
  { name: 'History', path: '/history', icon: Clock },
  { name: 'Profile', path: '/profile', icon: User },
];

export function Sidebar() {
  const [isOpen, setIsOpen] = useState(false);
  const location = useLocation();
  const { logout, user } = useAuth();
  const { isDark, toggleTheme } = useTheme();

  const isActive = (path: string) => location.pathname === path;

  return (
    <>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="lg:hidden fixed top-4 left-4 z-30 p-2 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700"
      >
        {isOpen ? <X size={20} /> : <Menu size={20} />}
      </button>

      {isOpen && (
        <div
          className="lg:hidden fixed inset-0 z-40 bg-black/50"
          onClick={() => setIsOpen(false)}
        />
      )}

      <aside
        className={`fixed top-0 left-0 z-40 h-screen w-64 bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 transition-transform duration-300 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        } lg:translate-x-0`}
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center gap-2 px-6 py-5 border-b border-gray-200 dark:border-gray-800">
            <Shield className="text-blue-600" size={28} />
            <div>
              <h1 className="text-lg font-bold text-gray-900 dark:text-white">FinRelief AI</h1>
              <p className="text-xs text-gray-500 dark:text-gray-400">Financial Recovery</p>
            </div>
          </div>

          <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
            {navigation.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setIsOpen(false)}
                  className={isActive(item.path) ? 'sidebar-link-active' : 'sidebar-link'}
                >
                  <Icon size={20} />
                  <span>{item.name}</span>
                </Link>
              );
            })}
          </nav>

          <div className="px-3 py-4 border-t border-gray-200 dark:border-gray-800 space-y-1">
            <button
              onClick={toggleTheme}
              className="sidebar-link w-full"
            >
              {isDark ? <Sun size={20} /> : <Moon size={20} />}
              <span>{isDark ? 'Light Mode' : 'Dark Mode'}</span>
            </button>

            <Link to="/settings" className="sidebar-link">
              <Settings size={20} />
              <span>Settings</span>
            </Link>

            <div className="px-4 py-2 text-sm text-gray-500 dark:text-gray-400">
              {user?.full_name}
            </div>

            <button
              onClick={logout}
              className="sidebar-link w-full text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-900/20"
            >
              <LogOut size={20} />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
