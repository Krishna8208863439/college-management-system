import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { ClipboardList, Check, X, Save } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { attendanceService, academicService } from '@/services/api';

export default function AttendancePage() {
  const [selectedBatch, setSelectedBatch] = useState('');
  const [selectedSubject, setSelectedSubject] = useState('');
  const [sessionDate, setSessionDate] = useState(new Date().toISOString().split('T')[0]);

  const { data: batches } = useQuery({
    queryKey: ['batches'],
    queryFn: () => academicService.getBatches().then((r) => r.data),
  });

  const mockStudents = [
    { id: '1', roll_number: 'CS21001', name: 'Aarav Sharma', status: 'present' },
    { id: '2', roll_number: 'CS21002', name: 'Priya Patel', status: 'present' },
    { id: '3', roll_number: 'CS21003', name: 'Rahul Singh', status: 'absent' },
    { id: '4', roll_number: 'CS21004', name: 'Sneha Rao', status: 'present' },
    { id: '5', roll_number: 'CS21005', name: 'Kiran Kumar', status: 'late' },
  ];

  const [attendance, setAttendance] = useState<Record<string, string>>(
    Object.fromEntries(mockStudents.map((s) => [s.id, s.status]))
  );

  const mark = (id: string, status: string) => {
    setAttendance((prev) => ({ ...prev, [id]: status }));
  };

  const saveAttendance = () => {
    toast.success('Attendance saved successfully!');
  };

  const counts = {
    present: Object.values(attendance).filter((v) => v === 'present').length,
    absent: Object.values(attendance).filter((v) => v === 'absent').length,
    late: Object.values(attendance).filter((v) => v === 'late').length,
  };

  return (
    <DashboardLayout title="Mark Attendance">
      <div className="space-y-5">
        {/* Controls */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-xs font-medium text-gray-600">Batch</label>
              <select
                value={selectedBatch}
                onChange={(e) => setSelectedBatch(e.target.value)}
                className="w-full rounded-lg border border-gray-200 px-3 py-2.5 text-sm focus:border-primary-400 focus:outline-none"
              >
                <option value="">Select Batch</option>
                {(batches?.items ?? []).map((b: any) => (
                  <option key={b.id} value={b.id}>{b.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-gray-600">Subject</label>
              <input
                type="text"
                value={selectedSubject}
                onChange={(e) => setSelectedSubject(e.target.value)}
                placeholder="Subject name"
                className="w-full rounded-lg border border-gray-200 px-3 py-2.5 text-sm focus:border-primary-400 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-gray-600">Date</label>
              <input
                type="date"
                value={sessionDate}
                onChange={(e) => setSessionDate(e.target.value)}
                className="w-full rounded-lg border border-gray-200 px-3 py-2.5 text-sm focus:border-primary-400 focus:outline-none"
              />
            </div>
          </div>
        </div>

        {/* Summary */}
        <div className="grid grid-cols-3 gap-4">
          <div className="rounded-xl bg-green-50 p-4 text-center">
            <p className="text-2xl font-bold text-green-700">{counts.present}</p>
            <p className="text-xs text-green-600">Present</p>
          </div>
          <div className="rounded-xl bg-red-50 p-4 text-center">
            <p className="text-2xl font-bold text-red-700">{counts.absent}</p>
            <p className="text-xs text-red-600">Absent</p>
          </div>
          <div className="rounded-xl bg-amber-50 p-4 text-center">
            <p className="text-2xl font-bold text-amber-700">{counts.late}</p>
            <p className="text-xs text-amber-600">Late</p>
          </div>
        </div>

        {/* Student List */}
        <div className="rounded-xl bg-white shadow-card overflow-hidden">
          <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">
            <div className="flex items-center gap-2">
              <ClipboardList size={18} className="text-primary-600" />
              <h3 className="text-sm font-semibold text-gray-700">Students ({mockStudents.length})</h3>
            </div>
            <button
              onClick={saveAttendance}
              className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700"
            >
              <Save size={14} />
              Save
            </button>
          </div>
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Roll No.</th>
                <th className="px-5 py-3 text-left">Name</th>
                <th className="px-5 py-3 text-center">Mark Attendance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {mockStudents.map((student) => {
                const status = attendance[student.id];
                return (
                  <tr key={student.id} className="hover:bg-gray-50">
                    <td className="px-5 py-3 font-mono text-xs text-gray-500">{student.roll_number}</td>
                    <td className="px-5 py-3 font-medium text-gray-800">{student.name}</td>
                    <td className="px-5 py-3">
                      <div className="flex justify-center gap-2">
                        {(['present', 'absent', 'late'] as const).map((s) => (
                          <button
                            key={s}
                            onClick={() => mark(student.id, s)}
                            className={`rounded-lg px-3 py-1 text-xs font-medium transition ${
                              status === s
                                ? s === 'present' ? 'bg-green-600 text-white'
                                  : s === 'absent' ? 'bg-red-600 text-white'
                                  : 'bg-amber-500 text-white'
                                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                            }`}
                          >
                            {s === 'present' ? <Check size={12} className="inline" /> :
                             s === 'absent' ? <X size={12} className="inline" /> : 'L'}
                            <span className="ml-1 capitalize">{s}</span>
                          </button>
                        ))}
                      </div>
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
