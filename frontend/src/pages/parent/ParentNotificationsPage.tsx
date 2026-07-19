import { useState } from 'react';
import { Bell, CheckCheck, AlertTriangle, Calendar, BookOpen, DollarSign, User } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import toast from 'react-hot-toast';

type NotificationType = 'attendance' | 'fee' | 'exam' | 'result' | 'general';

interface Notification {
  id: string;
  type: NotificationType;
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
  priority: 'high' | 'medium' | 'low';
}

const mockNotifications: Notification[] = [
  {
    id: 'n-1', type: 'attendance', priority: 'high', read: false,
    title: 'Low Attendance Alert ⚠️',
    message: 'Rahul\'s attendance in Machine Learning has dropped to 70%, below the required 75% threshold.',
    timestamp: '2024-07-19T09:15:00Z'
  },
  {
    id: 'n-2', type: 'fee', priority: 'high', read: false,
    title: 'Fee Payment Reminder 💳',
    message: 'Semester 4 fees of ₹1,67,000 are due on September 30, 2024. Please ensure timely payment.',
    timestamp: '2024-07-18T11:00:00Z'
  },
  {
    id: 'n-3', type: 'exam', priority: 'medium', read: true,
    title: 'Exam Schedule Released 📋',
    message: 'End semester examination schedule has been published. Semester 4 exams start from October 5, 2024.',
    timestamp: '2024-07-17T14:30:00Z'
  },
  {
    id: 'n-4', type: 'result', priority: 'medium', read: true,
    title: 'Mid-Semester Results Published ✅',
    message: 'Rahul\'s mid-semester results are now available. Overall GPA: 7.8. View full report card online.',
    timestamp: '2024-07-15T16:00:00Z'
  },
  {
    id: 'n-5', type: 'general', priority: 'low', read: true,
    title: 'College Annual Day 2024 🎉',
    message: 'The Annual Day celebration will be held on August 15, 2024 at the college auditorium. Parents are invited.',
    timestamp: '2024-07-10T09:00:00Z'
  },
];

const typeConfig: Record<NotificationType, { icon: any; bg: string; text: string }> = {
  attendance: { icon: Calendar, bg: 'bg-red-50', text: 'text-red-500' },
  fee: { icon: DollarSign, bg: 'bg-amber-50', text: 'text-amber-500' },
  exam: { icon: BookOpen, bg: 'bg-blue-50', text: 'text-blue-500' },
  result: { icon: User, bg: 'bg-green-50', text: 'text-green-500' },
  general: { icon: Bell, bg: 'bg-gray-50', text: 'text-gray-500' },
};

function timeAgo(iso: string) {
  const diff = Date.now() - new Date(iso).getTime();
  const days = Math.floor(diff / 86400000);
  if (days === 0) return 'Today';
  if (days === 1) return 'Yesterday';
  return `${days} days ago`;
}

export default function ParentNotificationsPage() {
  const [notifications, setNotifications] = useState<Notification[]>(mockNotifications);
  const [filter, setFilter] = useState<'all' | NotificationType>('all');

  const unreadCount = notifications.filter((n) => !n.read).length;

  const markAllRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
    toast.success('All notifications marked as read.');
  };

  const markRead = (id: string) => {
    setNotifications((prev) => prev.map((n) => n.id === id ? { ...n, read: true } : n));
  };

  const filtered = notifications.filter((n) => filter === 'all' || n.type === filter);

  const tabs: Array<{ key: 'all' | NotificationType; label: string }> = [
    { key: 'all', label: 'All' },
    { key: 'attendance', label: 'Attendance' },
    { key: 'fee', label: 'Fees' },
    { key: 'exam', label: 'Exams' },
    { key: 'result', label: 'Results' },
    { key: 'general', label: 'General' },
  ];

  return (
    <DashboardLayout title="Parent Notifications">
      <div className="space-y-5 max-w-3xl">
        {/* Header bar */}
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div className="flex items-center gap-2">
            <Bell size={20} className="text-primary-500" />
            <span className="text-sm font-bold text-gray-700">
              {unreadCount > 0 ? `${unreadCount} Unread Notifications` : 'All caught up! 🎉'}
            </span>
          </div>
          {unreadCount > 0 && (
            <button
              onClick={markAllRead}
              className="flex items-center gap-1.5 rounded-lg border border-gray-200 px-3 py-1.5 text-xs font-semibold text-gray-500 hover:bg-gray-50 transition-colors"
            >
              <CheckCheck size={14} />
              Mark all read
            </button>
          )}
        </div>

        {/* Filter Tabs */}
        <div className="flex gap-2 overflow-x-auto pb-1">
          {tabs.map((t) => (
            <button
              key={t.key}
              onClick={() => setFilter(t.key)}
              className={`shrink-0 rounded-full px-4 py-1.5 text-xs font-bold transition-all ${
                filter === t.key
                  ? 'bg-primary-600 text-white shadow-md shadow-primary-600/20'
                  : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Notification Timeline */}
        <div className="space-y-3">
          {filtered.length === 0 ? (
            <div className="rounded-xl border border-gray-100 bg-white p-10 text-center text-xs text-gray-400">
              No notifications in this category.
            </div>
          ) : (
            filtered.map((n) => {
              const cfg = typeConfig[n.type];
              return (
                <div
                  key={n.id}
                  onClick={() => markRead(n.id)}
                  className={`cursor-pointer rounded-xl border p-5 transition-all hover:shadow-sm ${
                    n.read ? 'border-gray-100 bg-white' : 'border-primary-100 bg-primary-50/20'
                  }`}
                >
                  <div className="flex items-start gap-4">
                    <div className={`rounded-xl p-2.5 ${cfg.bg} shrink-0 mt-0.5`}>
                      <cfg.icon size={16} className={cfg.text} />
                    </div>
                    <div className="flex-1 space-y-1 min-w-0">
                      <div className="flex items-start justify-between gap-2">
                        <p className={`text-sm font-bold truncate ${n.read ? 'text-gray-700' : 'text-gray-900'}`}>
                          {n.title}
                        </p>
                        <div className="flex items-center gap-2 shrink-0">
                          {!n.read && (
                            <span className="h-2 w-2 rounded-full bg-primary-500 shrink-0 animate-pulse" />
                          )}
                          <span className={`rounded-full px-2 py-0.5 text-[9px] font-bold uppercase ${
                            n.priority === 'high' ? 'bg-red-100 text-red-600' :
                            n.priority === 'medium' ? 'bg-amber-100 text-amber-600' :
                            'bg-gray-100 text-gray-500'
                          }`}>
                            {n.priority}
                          </span>
                        </div>
                      </div>
                      <p className="text-xs text-gray-500 leading-relaxed">{n.message}</p>
                      <p className="text-[10px] text-gray-400 font-medium pt-1">{timeAgo(n.timestamp)}</p>
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
