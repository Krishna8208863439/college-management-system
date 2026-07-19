import DashboardLayout from '@/components/layout/DashboardLayout';
import { Trophy, Download } from 'lucide-react';

export default function StudentResultsPage() {
  const results = [
    { subject: 'Data Structures', internal: 26, midterm: 28, final: 72, total: 126, grade: 'A', credits: 4 },
    { subject: 'Operating Systems', internal: 22, midterm: 24, final: 65, total: 111, grade: 'B', credits: 4 },
    { subject: 'Database MGMT', internal: 24, midterm: 26, final: 68, total: 118, grade: 'B+', credits: 3 },
    { subject: 'Computer Networks', internal: 20, midterm: 22, final: 60, total: 102, grade: 'B', credits: 3 },
    { subject: 'Software Engg', internal: 25, midterm: 27, final: 70, total: 122, grade: 'A-', credits: 3 },
  ];

  const sgpa = 8.2;

  return (
    <DashboardLayout title="Examination Results">
      <div className="mb-5 flex items-center gap-4">
        <div className="rounded-xl bg-gradient-to-br from-primary-600 to-accent-500 p-6 text-white">
          <div className="flex items-center gap-3">
            <Trophy size={28} />
            <div>
              <p className="text-sm opacity-80">Semester 4 SGPA</p>
              <p className="text-4xl font-bold">{sgpa}</p>
            </div>
          </div>
        </div>
        <button className="flex items-center gap-2 rounded-xl border border-gray-200 px-4 py-3 text-sm font-medium text-gray-600 hover:bg-gray-50">
          <Download size={16} />
          Download Marksheet
        </button>
      </div>

      <div className="rounded-xl bg-white shadow-card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-xs text-gray-500">
            <tr>
              <th className="px-5 py-3 text-left">Subject</th>
              <th className="px-5 py-3 text-center">Internal (30)</th>
              <th className="px-5 py-3 text-center">Midterm (30)</th>
              <th className="px-5 py-3 text-center">Final (140)</th>
              <th className="px-5 py-3 text-center">Total (200)</th>
              <th className="px-5 py-3 text-center">Grade</th>
              <th className="px-5 py-3 text-center">Credits</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-50">
            {results.map((r) => (
              <tr key={r.subject} className="hover:bg-gray-50">
                <td className="px-5 py-3 font-medium text-gray-800">{r.subject}</td>
                <td className="px-5 py-3 text-center text-gray-600">{r.internal}</td>
                <td className="px-5 py-3 text-center text-gray-600">{r.midterm}</td>
                <td className="px-5 py-3 text-center text-gray-600">{r.final}</td>
                <td className="px-5 py-3 text-center font-semibold">{r.total}</td>
                <td className="px-5 py-3 text-center">
                  <span className="rounded-full bg-primary-100 px-2.5 py-0.5 text-xs font-bold text-primary-700">
                    {r.grade}
                  </span>
                </td>
                <td className="px-5 py-3 text-center text-gray-500">{r.credits}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}
