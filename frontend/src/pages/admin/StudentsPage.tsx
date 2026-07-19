import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { UserPlus, Search, Download, Eye, Pencil, Trash2 } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { studentService } from '@/services/api';

export default function StudentsPage() {
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ['students', search, page],
    queryFn: () => studentService.list({ search, page, limit: 20 }).then((r) => r.data),
  });

  // Mock data
  const mockStudents = Array.from({ length: 10 }, (_, i) => ({
    id: `student-${i}`,
    roll_number: `CS21${String(i + 1).padStart(3, '0')}`,
    full_name: ['Aarav Sharma', 'Priya Patel', 'Rahul Singh', 'Sneha Rao', 'Kiran Kumar',
                'Arjun Nair', 'Meera Iyer', 'Rohan Gupta', 'Ananya Joshi', 'Vikram Das'][i],
    department: 'Computer Science',
    semester: Math.ceil(Math.random() * 8),
    face_registered: i % 3 !== 0,
  }));

  const students = data?.items ?? mockStudents;

  return (
    <DashboardLayout title="Student Management">
      <div className="space-y-5">
        {/* Toolbar */}
        <div className="flex items-center justify-between gap-4">
          <div className="relative flex-1 max-w-xs">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by name or roll no."
              className="w-full rounded-lg border border-gray-200 py-2.5 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
            />
          </div>
          <div className="flex gap-2">
            <button className="flex items-center gap-2 rounded-lg border border-gray-200 px-4 py-2.5 text-sm text-gray-600 hover:bg-gray-50">
              <Download size={16} />
              Export
            </button>
            <button className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-primary-700">
              <UserPlus size={16} />
              Add Student
            </button>
          </div>
        </div>

        {/* Table */}
        <div className="rounded-xl bg-white shadow-card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Roll No.</th>
                <th className="px-5 py-3 text-left">Name</th>
                <th className="px-5 py-3 text-left">Department</th>
                <th className="px-5 py-3 text-center">Semester</th>
                <th className="px-5 py-3 text-center">Face Enrolled</th>
                <th className="px-5 py-3 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {students.map((s: any) => (
                <tr key={s.id} className="hover:bg-gray-50">
                  <td className="px-5 py-3 font-mono text-xs text-gray-500">{s.roll_number}</td>
                  <td className="px-5 py-3 font-medium text-gray-800">{s.full_name}</td>
                  <td className="px-5 py-3 text-gray-600">{s.department}</td>
                  <td className="px-5 py-3 text-center text-gray-600">Sem {s.semester}</td>
                  <td className="px-5 py-3 text-center">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${s.face_registered ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                      {s.face_registered ? '✅ Enrolled' : 'Not enrolled'}
                    </span>
                  </td>
                  <td className="px-5 py-3">
                    <div className="flex justify-center gap-2">
                      <button className="rounded p-1 text-gray-400 hover:text-primary-600"><Eye size={15} /></button>
                      <button className="rounded p-1 text-gray-400 hover:text-amber-600"><Pencil size={15} /></button>
                      <button className="rounded p-1 text-gray-400 hover:text-red-600"><Trash2 size={15} /></button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
