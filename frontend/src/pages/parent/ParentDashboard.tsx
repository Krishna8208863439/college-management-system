import DashboardLayout from '@/components/layout/DashboardLayout';
import { Users, ClipboardList, DollarSign, Brain } from 'lucide-react';

export default function ParentDashboard() {
  const mockChild = {
    name: 'Rahul Kumar',
    roll: 'CS21001',
    semester: 4,
    attendance_pct: 81.5,
    cgpa: 7.8,
    fee_status: 'pending',
    ai_risk: 'low',
  };

  return (
    <DashboardLayout title="Parent Dashboard">
      <div className="mb-6 rounded-xl bg-gradient-to-r from-primary-600 to-accent-500 p-6 text-white">
        <p className="text-sm opacity-80">Monitoring</p>
        <h2 className="text-2xl font-bold">{mockChild.name}</h2>
        <p className="text-sm opacity-80">Roll: {mockChild.roll} | Semester {mockChild.semester}</p>
      </div>

      <div className="grid grid-cols-2 gap-5 lg:grid-cols-4">
        {[
          { label: 'Attendance', value: `${mockChild.attendance_pct}%`, icon: <ClipboardList size={20} />, bg: 'bg-blue-500', note: mockChild.attendance_pct >= 75 ? '✅ Good' : '⚠️ Low' },
          { label: 'Current CGPA', value: mockChild.cgpa, icon: <Users size={20} />, bg: 'bg-green-500', note: 'Semester 3' },
          { label: 'Fee Status', value: mockChild.fee_status, icon: <DollarSign size={20} />, bg: 'bg-amber-500', note: 'Check details' },
          { label: 'AI Risk Level', value: mockChild.ai_risk, icon: <Brain size={20} />, bg: 'bg-purple-500', note: 'AI Assessment' },
        ].map((s) => (
          <div key={s.label} className="rounded-xl bg-white p-5 shadow-card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-gray-500">{s.label}</p>
                <p className="mt-1 text-xl font-bold capitalize text-gray-800">{s.value}</p>
                <p className="text-xs text-gray-400">{s.note}</p>
              </div>
              <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${s.bg} text-white`}>
                {s.icon}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 rounded-xl bg-white p-6 shadow-card">
        <h3 className="mb-4 text-sm font-semibold text-gray-700">Attendance by Subject</h3>
        {[
          { subject: 'Data Structures', pct: 88 },
          { subject: 'Operating Systems', pct: 75 },
          { subject: 'Database Management', pct: 84 },
          { subject: 'Computer Networks', pct: 78 },
        ].map((s) => (
          <div key={s.subject} className="mb-3">
            <div className="mb-1 flex justify-between text-xs">
              <span className="text-gray-600">{s.subject}</span>
              <span className={`font-semibold ${s.pct >= 85 ? 'text-green-600' : s.pct >= 75 ? 'text-amber-600' : 'text-red-600'}`}>
                {s.pct}%
              </span>
            </div>
            <div className="h-2 rounded-full bg-gray-100">
              <div
                className={`h-2 rounded-full ${s.pct >= 85 ? 'bg-green-500' : s.pct >= 75 ? 'bg-amber-500' : 'bg-red-500'}`}
                style={{ width: `${s.pct}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </DashboardLayout>
  );
}
