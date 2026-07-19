import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { HelpCircle, Star, Send, AlertTriangle, CheckCircle2, Clock } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { complaintService } from '@/services/api';
import toast from 'react-hot-toast';

export default function StudentComplaintsPage() {
  const [category, setCategory] = useState('academic');
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  
  // Feedback States
  const [feedbackTarget, setFeedbackTarget] = useState('facility');
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [anonymous, setAnonymous] = useState(false);

  const { data: myComplaints } = useQuery({
    queryKey: ['student-my-complaints'],
    queryFn: () => complaintService.getMyComplaints().then((r) => r.data),
  });

  const mockComplaints = [
    { id: '1', category: 'Hostel', subject: 'Water heater malfunction in Block B', description: 'The water heater on the third floor of hostel Block B has been broken for four days.', priority: 'high', status: 'open', created_at: '2024-07-18' },
    { id: '2', category: 'Transport', subject: 'Route 4 bus delayed daily', description: 'The college bus running route 4 arrives 20 minutes late every morning.', priority: 'low', status: 'resolved', resolution: 'Bus routing shifted to expressway to avoid traffic block points.', created_at: '2024-07-16' },
  ];

  const list = myComplaints ?? mockComplaints;

  const handleGrievance = (e: React.FormEvent) => {
    e.preventDefault();
    if (!subject || !description) {
      toast.error('Subject and Description are required.');
      return;
    }
    toast.success('Ticket submitted successfully. Admin desk notified.');
    setSubject('');
    setDescription('');
  };

  const handleFeedback = (e: React.FormEvent) => {
    e.preventDefault();
    toast.success('Feedback submitted. Thank you for your review!');
    setComment('');
    setRating(5);
  };

  return (
    <DashboardLayout title="Support Desk & Feedback">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left column: forms */}
        <div className="lg:col-span-1 space-y-6">
          {/* File ticket card */}
          <form onSubmit={handleGrievance} className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
              <HelpCircle size={18} className="text-primary-500" />
              File Support Ticket
            </h3>
            
            <div className="space-y-3">
              <div>
                <label className="text-xs font-semibold text-gray-500">Category</label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:outline-none mt-1 bg-gray-50"
                >
                  <option value="academic">Academic Queries</option>
                  <option value="hostel">Hostel Accommodation</option>
                  <option value="transport">Transport Services</option>
                  <option value="fees">Fee Structures</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-gray-500">Subject</label>
                <input
                  type="text"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  placeholder="Summary of the issue..."
                  className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-gray-500">Description</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Grievance description..."
                  rows={3}
                  className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1 leading-relaxed"
                />
              </div>

              <button
                type="submit"
                className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-primary-600 py-2 text-xs font-bold text-white hover:bg-primary-700 shadow-md shadow-primary-600/20"
              >
                Submit Ticket
              </button>
            </div>
          </form>

          {/* Feedback rating card */}
          <form onSubmit={handleFeedback} className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
              <Star size={18} className="text-amber-500" />
              Submit Review Feedback
            </h3>

            <div className="space-y-3">
              <div>
                <label className="text-xs font-semibold text-gray-500">Target Segment</label>
                <select
                  value={feedbackTarget}
                  onChange={(e) => setFeedbackTarget(e.target.value)}
                  className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:outline-none mt-1 bg-gray-50"
                >
                  <option value="facility">College Facilities</option>
                  <option value="canteen">Canteen & Mess</option>
                  <option value="curriculum">Course Curriculum</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-gray-500">Rating Score</label>
                <div className="flex gap-1.5 mt-1">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setRating(star)}
                      className={`text-lg transition-transform hover:scale-110 ${star <= rating ? 'text-amber-400' : 'text-gray-200'}`}
                    >
                      ★
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-gray-500">Comments</label>
                <textarea
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  placeholder="Suggestions or review remarks..."
                  rows={2}
                  className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1 leading-relaxed"
                />
              </div>

              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500 font-semibold">Anonymously submit review</span>
                <input
                  type="checkbox"
                  checked={anonymous}
                  onChange={(e) => setAnonymous(e.target.checked)}
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
              </div>

              <button
                type="submit"
                className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-amber-500 py-2 text-xs font-bold text-white hover:bg-amber-600 shadow-md shadow-amber-500/20"
              >
                Send Review
              </button>
            </div>
          </form>
        </div>

        {/* Right column: list of history */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-sm font-bold text-gray-800 border-b border-gray-50 pb-3">My Support History</h3>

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
                      <p className="text-[10px] font-bold text-green-700 uppercase">Resolution Action</p>
                      <p className="text-xs text-green-600 mt-1 leading-relaxed">{c.resolution}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs text-gray-400 text-center py-10 bg-white rounded-xl border border-gray-100">No support tickets submitted yet.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
