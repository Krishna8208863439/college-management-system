import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Bell, Search, Plus, Pin, Calendar, Tag, User } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { noticeService } from '@/services/api';
import toast from 'react-hot-toast';

export default function NoticesPage() {
  const [search, setSearch] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [category, setCategory] = useState('general');
  const [target, setTarget] = useState('all');

  const { data: notices } = useQuery({
    queryKey: ['notices'],
    queryFn: () => noticeService.list().then((r) => r.data),
  });

  const mockNotices = [
    { id: '1', title: '📢 Semester 4 Examinations Schedule', content: 'End semester exams for Semester 4 commence from November 15. Detailed schedule is uploaded in the results portal.', category: 'exam', target_role: 'all', is_pinned: true, published_at: '2024-07-18' },
    { id: '2', title: '📚 Library Extended Hours during Exam Season', content: 'Library will remain open until 9 PM starting next Monday. Maintain absolute silence in reading areas.', category: 'academic', target_role: 'student', is_pinned: false, published_at: '2024-07-17' },
    { id: '3', title: '⚠️ Mandatory Attendance Reminder for Teachers', content: 'Ensure all face-recognition logs are finalized by the end of each session.', category: 'urgent', target_role: 'teacher', is_pinned: false, published_at: '2024-07-16' },
  ];

  const noticesList = notices ?? mockNotices;
  const filteredNotices = noticesList.filter((n: any) =>
    n.title.toLowerCase().includes(search.toLowerCase()) ||
    n.content.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <DashboardLayout title="Notice Board & Events">
      <div className="space-y-6">
        {/* Toolbar */}
        <div className="flex items-center justify-between gap-4">
          <div className="relative flex-1 max-w-xs">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search announcements..."
              className="w-full rounded-lg border border-gray-200 py-2 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
            />
          </div>
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700"
          >
            <Plus size={16} />
            Post Notice
          </button>
        </div>

        {/* Notices Board List */}
        <div className="space-y-4">
          {filteredNotices.map((n: any) => (
            <div key={n.id} className={`rounded-xl bg-white p-6 shadow-card border transition-all duration-300 ${
              n.is_pinned ? 'border-primary-200 bg-primary-50/5' : 'border-gray-100'
            }`}>
              <div className="flex justify-between items-start">
                <div className="space-y-1.5 flex-1 pr-4">
                  <div className="flex items-center gap-2 flex-wrap">
                    {n.is_pinned && (
                      <span className="flex items-center gap-1 rounded bg-primary-100 px-2 py-0.5 text-[10px] font-bold text-primary-700 uppercase">
                        <Pin size={10} />
                        Pinned
                      </span>
                    )}
                    <span className={`rounded px-2 py-0.5 text-[10px] font-semibold uppercase ${
                      n.category === 'exam' ? 'bg-purple-100 text-purple-700' :
                      n.category === 'urgent' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-700'
                    }`}>
                      {n.category}
                    </span>
                    <span className="flex items-center gap-1 text-[10px] text-gray-400 font-semibold uppercase bg-gray-50 px-2 py-0.5 rounded">
                      <User size={10} />
                      Target: {n.target_role}
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-gray-800">{n.title}</h3>
                </div>
                <span className="text-[10px] text-gray-400 font-medium font-mono">{n.published_at}</span>
              </div>
              
              <p className="text-sm text-gray-600 mt-3 leading-relaxed">{n.content}</p>
              
              <div className="border-t border-gray-50 mt-5 pt-4 flex justify-between items-center text-xs">
                <div className="flex gap-2">
                  <button
                    onClick={() => toast.success('Notice pin status toggled!')}
                    className="text-gray-400 hover:text-primary-600 transition-colors"
                  >
                    <Pin size={14} />
                  </button>
                </div>
                <button
                  onClick={() => toast.success('Notice deleted successfully!')}
                  className="text-red-500 font-semibold hover:underline"
                >
                  Delete Notice
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Add Modal */}
        {showAddModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm">
            <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-lg">
              <h3 className="text-lg font-bold text-gray-800">Publish Notice</h3>
              <div className="space-y-4 mt-4">
                <div>
                  <label className="text-xs font-semibold text-gray-500">Notice Title</label>
                  <input
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g. Schedule for Sports Meet 2024"
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs font-semibold text-gray-500">Category</label>
                    <select
                      value={category}
                      onChange={(e) => setCategory(e.target.value)}
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:outline-none mt-1"
                    >
                      <option value="general">General</option>
                      <option value="exam">Exam</option>
                      <option value="academic">Academic</option>
                      <option value="urgent">Urgent</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-gray-500">Target Role</label>
                    <select
                      value={target}
                      onChange={(e) => setTarget(e.target.value)}
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:outline-none mt-1"
                    >
                      <option value="all">All Roles</option>
                      <option value="student">Students</option>
                      <option value="teacher">Teachers</option>
                      <option value="parent">Parents</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="text-xs font-semibold text-gray-500">Notice Content</label>
                  <textarea
                    value={content}
                    onChange={(e) => setContent(e.target.value)}
                    placeholder="Detailed notice body..."
                    rows={4}
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
              </div>
              <div className="mt-6 flex justify-end gap-3">
                <button
                  onClick={() => setShowAddModal(false)}
                  className="rounded-lg border border-gray-200 px-4 py-2 text-xs font-semibold text-gray-600 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={() => {
                    if (!title || !content) {
                      toast.error('Title and Content are required');
                      return;
                    }
                    toast.success('Notice published successfully!');
                    setShowAddModal(false);
                    setTitle('');
                    setContent('');
                  }}
                  className="rounded-lg bg-primary-600 px-4 py-2 text-xs font-semibold text-white hover:bg-primary-700"
                >
                  Publish Notice
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
