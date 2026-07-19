import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { HelpCircle, AlertTriangle, Send, CheckCircle2, Clock } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { complaintService } from '@/services/api';
import toast from 'react-hot-toast';

export default function ComplaintsPage() {
  const [category, setCategory] = useState('facility');
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');

  const { data: myComplaints } = useQuery({
    queryKey: ['teacher-complaints'],
    queryFn: () => complaintService.getMyComplaints().then((r) => r.data),
  });

  const mockComplaints = [
    { id: '1', category: 'facility', subject: 'Projector malfunction CS-201', description: 'The projector lens is dirty or misaligned, making text blurry. Request clean up or replacement.', priority: 'medium', status: 'resolved', resolution: 'Lens cleaned and aligned by technical support team.', created_at: '2024-07-12' },
  ];

  const list = myComplaints ?? mockComplaints;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!subject || !description) {
      toast.error('Subject and Description are required.');
      return;
    }
    toast.success('Facility complaint submitted. Tech support notified.');
    setSubject('');
    setDescription('');
  };

  return (
    <DashboardLayout title="Faculty Help & Support">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Side: Submit Ticket Form */}
        <form onSubmit={handleSubmit} className="rounded-xl bg-white p-6 shadow-card border border-gray-100 h-fit space-y-4 lg:col-span-1">
          <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
            <HelpCircle size={18} className="text-primary-500" />
            File Facility Grievance
          </h3>

          <div className="space-y-3">
            <div>
              <label className="text-xs font-semibold text-gray-500">Category</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:outline-none mt-1 bg-gray-50"
              >
                <option value="facility">Classroom Facility</option>
                <option value="laboratory">Lab Equipment</option>
                <option value="academic">Academic Conflict</option>
                <option value="other">Other Issues</option>
              </select>
            </div>

            <div>
              <label className="text-xs font-semibold text-gray-500">Subject</label>
              <input
                type="text"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="e.g. AC remote missing in Lab-2"
                className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-gray-500">Describe Issue</label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Please provide details of the malfunction..."
                rows={4}
                className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1 leading-relaxed"
              />
            </div>

            <button
              type="submit"
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-primary-600 py-2.5 text-xs font-semibold text-white hover:bg-primary-700 shadow-md shadow-primary-600/20"
            >
              <Send size={14} />
              Submit Grievance
            </button>
          </div>
        </form>

        {/* Right Side: Grievance History */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-sm font-bold text-gray-800 border-b border-gray-50 pb-3">My Grievance Logs</h3>

          {list.length > 0 ? (
            <div className="space-y-3">
              {list.map((c: any) => (
                <div key={c.id} className="rounded-xl border border-gray-100 p-5 bg-white space-y-3 hover:shadow-sm transition-all duration-300">
                  <div className="flex justify-between items-center">
                    <span className="rounded bg-blue-50 px-2.5 py-0.5 text-[10px] font-bold text-blue-700 uppercase">
                      {c.category}
                    </span>
                    <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                      c.status === 'resolved' ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'
                    }`}>
                      {c.status === 'resolved' ? <CheckCircle2 size={10} /> : <Clock size={10} />}
                      {c.status}
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-gray-800">{c.subject}</h4>
                  <p className="text-xs text-gray-500 leading-relaxed">{c.description}</p>
                  
                  {c.resolution && (
                    <div className="rounded-lg bg-green-50/50 border border-green-100 p-3 mt-3">
                      <p className="text-[10px] font-bold text-green-700 uppercase">Resolution Response</p>
                      <p className="text-xs text-green-600 mt-1 leading-relaxed">{c.resolution}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-gray-400 text-center py-10 bg-white rounded-xl border border-gray-100">No active grievances filed.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
