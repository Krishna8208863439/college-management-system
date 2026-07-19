import DashboardLayout from '@/components/layout/DashboardLayout';
import { Download } from 'lucide-react';

export default function StudentAttendancePage() {
  const subjects = [
    { name: 'Data Structures', total: 45, present: 41, pct: 91.1 },
    { name: 'Operating Systems', total: 42, present: 33, pct: 78.6 },
    { name: 'Database Management', total: 40, present: 34, pct: 85.0 },
    { name: 'Computer Networks', total: 38, present: 28, pct: 73.7 },
    { name: 'Software Engineering', total: 35, present: 31, pct: 88.6 },
  ];

  return (
    <DashboardLayout title="My Attendance">
      <div className="rounded-xl bg-white shadow-card overflow-hidden">
        <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">
          <h3 className="text-sm font-semibold text-gray-700">Semester Attendance Report</h3>
          <button className="flex items-center gap-2 rounded-lg border border-gray-200 px-3 py-2 text-xs font-medium text-gray-600 hover:bg-gray-50">
            <Download size={14} />
            Download PDF
          </button>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-xs text-gray-500">
            <tr>
              <th className="px-5 py-3 text-left">Subject</th>
              <th className="px-5 py-3 text-center">Total Classes</th>
              <th className="px-5 py-3 text-center">Present</th>
              <th className="px-5 py-3 text-center">Absent</th>
              <th className="px-5 py-3 text-center">Percentage</th>
              <th className="px-5 py-3 text-center">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50">
            {subjects.map((s) => (
              <tr key={s.name} className="hover:bg-gray-50">
                <td className="px-5 py-3 font-medium text-gray-800">{s.name}</td>
                <td className="px-5 py-3 text-center text-gray-600">{s.total}</td>
                <td className="px-5 py-3 text-center text-green-600 font-medium">{s.present}</td>
                <td className="px-5 py-3 text-center text-red-500">{s.total - s.present}</td>
                <td className="px-5 py-3 text-center">
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-1.5 rounded-full bg-gray-100">
                      <div
                        className={`h-1.5 rounded-full ${s.pct >= 85 ? 'bg-green-500' : s.pct >= 75 ? 'bg-amber-500' : 'bg-red-500'}`}
                        style={{ width: `${s.pct}%` }}
                      />
                    </div>
                    <span className={`text-xs font-semibold w-12 ${s.pct >= 85 ? 'text-green-600' : s.pct >= 75 ? 'text-amber-600' : 'text-red-600'}`}>
                      {s.pct.toFixed(1)}%
                    </span>
                  </div>
                </td>
                <td className="px-5 py-3 text-center">
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${s.pct >= 75 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                    {s.pct >= 75 ? 'Eligible' : 'Short'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}
