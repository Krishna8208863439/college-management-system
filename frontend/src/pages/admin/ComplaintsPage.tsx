import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { MessageSquare, Check, Filter, AlertTriangle, Clock } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { complaintService } from '@/services/api';
import toast from 'react-hot-toast';

export default function ComplaintsPage() {
  const [filter, setFilter] = useState('all');
  const [activeComplaint, setActiveComplaint] = useState<any>(null);
  const [resolution, setResolution] = useState('');
  
  const queryClient = useQueryClient();

  const { data: complaintsList } = useQuery({
    queryKey: ['admin-complaints'],
    queryFn: () => complaintService.list().then((r) => r.data),
  });

  const mockComplaints = [
    { id: '1', category: 'Hostel', subject: 'Water heater malfunction in Block B', description: 'The water heater on the third floor of hostel Block B has been broken for four days. Students are facing extreme difficulties.', priority: 'high', status: 'open', user: { email: 'student01@college.edu' } },
    { id: '2', category: 'Academic', subject: 'Extra lecture slots conflict', description: 'Operating systems supplementary class conflicts with DBMS lab timetable timings. Requests rescheduling.', priority: 'medium', status: 'open', user: { email: 'student02@college.edu' } },
    { id: '3', category: 'Transport', subject: 'Route 4 bus delayed daily', description: 'The college bus running route 4 (Sector 21) arrives 20 minutes late every morning due to traffic routing.', priority: 'low', status: 'resolved', resolution: 'Bus routing shifted to expressway to avoid traffic block points.', user: { email: 'student03@college.edu' } },
  ];

  const list = complaintsList ?? mockComplaints;
  const filteredList = list.filter((c: any) => filter === 'all' || c.status === filter);

  return (
    <DashboardLayout title="Complaints Resolution Desk">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Side: Complaints List */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between border-b border-gray-100 pb-3">
            <h2 className="text-sm font-semibold text-gray-700 flex items-center gap-2">
              <Filter size={16} />
              Filter Tickets
            </h2>
            <div className="flex gap-2">
              {['all', 'open', 'resolved'].map((st) => (
                <button
                  key={st}
                  onClick={() => setFilter(st)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition-all ${
                    filter === st ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                  }`}
                >
                  {st}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            {filteredList.map((c: any) => (
              <div
                key={c.id}
                onClick={() => {
                  setActiveComplaint(c);
                  setResolution(c.resolution || '');
                }}
                className={`rounded-xl border p-5 bg-white cursor-pointer transition-all duration-300 hover:shadow-md ${
                  activeComplaint?.id === c.id ? 'border-primary-500 ring-2 ring-primary-500/10' : 'border-gray-100'
                }`}
              >
                <div className="flex justify-between items-start">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="rounded bg-blue-50 px-2.5 py-0.5 text-[10px] font-bold text-blue-700 uppercase">
                        {c.category}
                      </span>
                      <span className={`rounded px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                        c.priority === 'high' ? 'bg-red-50 text-red-600' :
                        c.priority === 'medium' ? 'bg-amber-50 text-amber-600' :
                        'bg-green-50 text-green-600'
                      }`}>
                        {c.priority} Priority
                      </span>
                    </div>
                    <h3 className="text-sm font-bold text-gray-800 mt-2">{c.subject}</h3>
                  </div>
                  <span className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                    c.status === 'resolved' ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'
                  }`}>
                    {c.status}
                  </span>
                </div>
                <p className="text-xs text-gray-500 line-clamp-2 mt-3 leading-relaxed">{c.description}</p>
                <div className="mt-4 pt-3 border-t border-gray-50 flex items-center justify-between text-[10px] text-gray-400">
                  <span>Filed by: {c.user?.email || 'Anonymous Student'}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right Side: Resolution Form */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 h-fit space-y-4">
          <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
            <MessageSquare size={18} className="text-primary-500" />
            Ticket Actions
          </h3>

          {activeComplaint ? (
            <div className="space-y-4">
              <div>
                <p className="text-[10px] text-gray-400 font-bold uppercase">Subject</p>
                <p className="text-sm font-bold text-gray-800 mt-0.5">{activeComplaint.subject}</p>
              </div>

              <div>
                <p className="text-[10px] text-gray-400 font-bold uppercase">Description</p>
                <p className="text-xs text-gray-600 mt-1 leading-relaxed bg-gray-50 p-3 rounded-lg border border-gray-100 max-h-36 overflow-y-auto">
                  {activeComplaint.description}
                </p>
              </div>

              {activeComplaint.status !== 'resolved' ? (
                <div className="space-y-3 pt-2">
                  <div>
                    <label className="text-[10px] text-gray-400 font-bold uppercase">Write Resolution</label>
                    <textarea
                      value={resolution}
                      onChange={(e) => setResolution(e.target.value)}
                      placeholder="Resolving updates..."
                      rows={4}
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1 leading-relaxed"
                    />
                  </div>
                  <button
                    onClick={() => {
                      if (!resolution) {
                        toast.error('Resolution text is required');
                        return;
                      }
                      toast.success('Ticket resolved and closed.');
                      setActiveComplaint(null);
                      setResolution('');
                    }}
                    className="flex w-full items-center justify-center gap-2 rounded-lg bg-green-600 py-2.5 text-xs font-semibold text-white hover:bg-green-700 shadow-md shadow-green-600/20"
                  >
                    <Check size={14} />
                    Resolve Ticket
                  </button>
                </div>
              ) : (
                <div className="rounded-lg bg-green-50 p-4 border border-green-200">
                  <p className="text-[10px] text-green-700 font-bold uppercase flex items-center gap-1">
                    <Check size={12} />
                    Resolution Filed
                  </p>
                  <p className="text-xs text-green-600 mt-1 leading-relaxed">{activeComplaint.resolution}</p>
                </div>
              )}
            </div>
          ) : (
            <p className="text-xs text-gray-400 text-center py-8">Select a complaint ticket from the list to take action.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
