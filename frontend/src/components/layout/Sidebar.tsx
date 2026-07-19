/**
 * Role-aware sidebar navigation.
 */
import { Link, useLocation } from 'react-router-dom';
import clsx from 'clsx';
import {
  LayoutDashboard, Users, BookOpen, Calendar, ClipboardList,
  DollarSign, Library, Bus, Home, Briefcase, Bell, MessageSquare,
  Brain, Camera, BarChart3, LogOut, ChevronLeft, ChevronRight,
  GraduationCap, FileText, Settings, UserCircle,
} from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '@/context/AuthContext';
import type { Role } from '@/types';

interface NavItem {
  label: string;
  href: string;
  icon: React.ReactNode;
}

const navConfig: Record<Role, NavItem[]> = {
  admin: [
    { label: 'Dashboard', href: '/admin', icon: <LayoutDashboard size={18} /> },
    { label: 'Students', href: '/admin/students', icon: <GraduationCap size={18} /> },
    { label: 'Teachers', href: '/admin/teachers', icon: <Users size={18} /> },
    { label: 'Departments', href: '/admin/departments', icon: <BookOpen size={18} /> },
    { label: 'Fee Management', href: '/admin/fees', icon: <DollarSign size={18} /> },
    { label: 'Placements', href: '/admin/placements', icon: <Briefcase size={18} /> },
    { label: 'Notices', href: '/admin/notices', icon: <Bell size={18} /> },
    { label: 'Complaints Desk', href: '/admin/complaints', icon: <MessageSquare size={18} /> },
    { label: 'Analytics', href: '/admin/analytics', icon: <BarChart3 size={18} /> },
    { label: 'Settings', href: '/admin/settings', icon: <Settings size={18} /> },
  ],
  teacher: [
    { label: 'Dashboard', href: '/teacher', icon: <LayoutDashboard size={18} /> },
    { label: 'Attendance', href: '/teacher/attendance', icon: <ClipboardList size={18} /> },
    { label: 'Face Recognition', href: '/teacher/face-attendance', icon: <Camera size={18} /> },
    { label: 'Marks Entry', href: '/teacher/marks', icon: <FileText size={18} /> },
    { label: 'AI Predictions', href: '/teacher/predictions', icon: <Brain size={18} /> },
    { label: 'Timetable', href: '/teacher/timetable', icon: <Calendar size={18} /> },
    { label: 'Complaints', href: '/teacher/complaints', icon: <MessageSquare size={18} /> },
    { label: 'Chatbot', href: '/chatbot', icon: <MessageSquare size={18} /> },
  ],
  student: [
    { label: 'Dashboard', href: '/student', icon: <LayoutDashboard size={18} /> },
    { label: 'Attendance', href: '/student/attendance', icon: <ClipboardList size={18} /> },
    { label: 'Results', href: '/student/results', icon: <BarChart3 size={18} /> },
    { label: 'Timetable', href: '/student/timetable', icon: <Calendar size={18} /> },
    { label: 'Library', href: '/student/library', icon: <Library size={18} /> },
    { label: 'Fee Status', href: '/student/fees', icon: <DollarSign size={18} /> },
    { label: 'Placements', href: '/student/placements', icon: <Briefcase size={18} /> },
    { label: 'AR Education', href: '/student/ar-education', icon: <Brain size={18} /> },
    { label: 'Complaints', href: '/student/complaints', icon: <MessageSquare size={18} /> },
    { label: 'AI Chatbot', href: '/chatbot', icon: <MessageSquare size={18} /> },
  ],
  parent: [
    { label: 'Dashboard', href: '/parent', icon: <LayoutDashboard size={18} /> },
    { label: 'Attendance', href: '/parent/attendance', icon: <ClipboardList size={18} /> },
    { label: 'Performance', href: '/parent/performance', icon: <BarChart3 size={18} /> },
    { label: 'Fee Status', href: '/parent/fees', icon: <DollarSign size={18} /> },
    { label: 'Notifications', href: '/parent/notifications', icon: <Bell size={18} /> },
  ],
};

export default function Sidebar() {
  const { user, role, logout } = useAuth();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);

  const items = navConfig[role ?? 'student'] ?? [];

  return (
    <aside
      className={clsx(
        'flex h-screen flex-col bg-gray-900 text-white transition-all duration-300',
        collapsed ? 'w-16' : 'w-64'
      )}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 border-b border-gray-700 px-4 py-5">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary-600">
          <GraduationCap size={20} className="text-white" />
        </div>
        {!collapsed && (
          <div className="overflow-hidden">
            <p className="truncate text-sm font-bold leading-tight">SmartCollege</p>
            <p className="truncate text-xs text-gray-400 capitalize">{role} Portal</p>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="ml-auto shrink-0 rounded p-1 hover:bg-gray-700"
          aria-label="Toggle sidebar"
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto px-2 py-4">
        <ul className="space-y-1">
          {items.map((item) => {
            const isActive =
              location.pathname === item.href ||
              (item.href !== '/admin' && item.href !== '/teacher' &&
               item.href !== '/student' && item.href !== '/parent' &&
               location.pathname.startsWith(item.href));
            return (
              <li key={item.href}>
                <Link
                  to={item.href}
                  className={clsx(
                    'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors',
                    isActive
                      ? 'bg-primary-600 text-white'
                      : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                  )}
                  title={collapsed ? item.label : undefined}
                >
                  <span className="shrink-0">{item.icon}</span>
                  {!collapsed && <span>{item.label}</span>}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* User Section */}
      <div className="border-t border-gray-700 p-3">
        <Link
          to="/profile"
          className="flex items-center gap-3 rounded-lg px-2 py-2 hover:bg-gray-800"
        >
          {user?.avatar_url ? (
            <img
              src={user.avatar_url}
              alt="avatar"
              className="h-8 w-8 shrink-0 rounded-full object-cover"
            />
          ) : (
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary-500">
              <UserCircle size={18} />
            </div>
          )}
          {!collapsed && (
            <div className="min-w-0 flex-1">
              <p className="truncate text-xs font-medium text-white">{user?.email}</p>
              <p className="truncate text-xs capitalize text-gray-400">{user?.role}</p>
            </div>
          )}
        </Link>
        <button
          onClick={logout}
          className={clsx(
            'mt-1 flex w-full items-center gap-3 rounded-lg px-2 py-2 text-sm',
            'text-gray-400 hover:bg-red-900/40 hover:text-red-400 transition-colors'
          )}
          title={collapsed ? 'Logout' : undefined}
        >
          <LogOut size={16} className="shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>
    </aside>
  );
}
