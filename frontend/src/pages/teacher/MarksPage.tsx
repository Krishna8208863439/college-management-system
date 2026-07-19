import DashboardLayout from '@/components/layout/DashboardLayout';
import { FileText, Save } from 'lucide-react';
import { useState } from 'react';
import toast from 'react-hot-toast';

export default function MarksPage() {
  const students = [
    { id: '1', roll: 'CS21001', name: 'Aarav Sharma' },
    { id: '2', roll: 'CS21002', name: 'Priya Patel' },
    { id: '3', roll: 'CS21003', name: 'Rahul Singh' },
    { id: '4', roll: 'CS21004', name: 'Sneha Rao' },
    { id: '5', roll: 'CS21005', name: 'Kiran Kumar' },
  ];

  const [marks, setMarks] = useState<Record<string, { internal: string; midterm: string; assignment: string }>>(() =>
    Object.fromEntries(students.map((s) => [s.id, { internal: '', midterm: '', assignment: '' }]))
  );

  return (
    <DashboardLayout title="Marks Entry">
      <div className="rounded-xl bg-white shadow-card overflow-hidden">
        <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">
          <div className="flex items-center gap-2">
            <FileText size={18} className="text-primary-600" />
            <h3 className="text-sm font-semibold text-gray-700">Enter Marks</h3>
          </div>
          <button
            onClick={() => toast.success('Marks saved!')}
            className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700"
          >
            <Save size={14} />
            Save All
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Roll No.</th>
                <th className="px-5 py-3 text-left">Name</th>
                <th className="px-5 py-3 text-center">Internal (30)</th>
                <th className="px-5 py-3 text-center">Midterm (30)</th>
                <th className="px-5 py-3 text-center">Assignment (10)</th>
                <th className="px-5 py-3 text-center">Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {students.map((s) => {
                const m = marks[s.id];
                const total = (parseFloat(m.internal) || 0) + (parseFloat(m.midterm) || 0) + (parseFloat(m.assignment) || 0);
                return (
                  <tr key={s.id} className="hover:bg-gray-50">
                    <td className="px-5 py-3 font-mono text-xs text-gray-500">{s.roll}</td>
                    <td className="px-5 py-3 font-medium text-gray-800">{s.name}</td>
                    {(['internal', 'midterm', 'assignment'] as const).map((field) => (
                      <td key={field} className="px-5 py-3 text-center">
                        <input
                          type="number"
                          min="0"
                          max={field === 'assignment' ? 10 : 30}
                          value={m[field]}
                          onChange={(e) => setMarks((prev) => ({
                            ...prev,
                            [s.id]: { ...prev[s.id], [field]: e.target.value },
                          }))}
                          className="w-16 rounded border border-gray-200 px-2 py-1 text-center text-sm focus:border-primary-400 focus:outline-none"
                        />
                      </td>
                    ))}
                    <td className="px-5 py-3 text-center">
                      <span className={`font-bold ${total >= 56 ? 'text-green-600' : total >= 28 ? 'text-amber-600' : 'text-red-600'}`}>
                        {total.toFixed(0)}/70
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
