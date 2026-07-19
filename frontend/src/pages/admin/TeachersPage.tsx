import DashboardLayout from '@/components/layout/DashboardLayout';
import { UserPlus, Eye, Pencil } from 'lucide-react';

export default function TeachersPage() {
  const teachers = Array.from({ length: 8 }, (_, i) => ({
    id: `t-${i}`,
    employee_id: `EMP${String(100 + i + 1)}`,
    name: ['Dr. Anand Kumar', 'Prof. Meena Sharma', 'Dr. Rajesh Patel', 'Prof. Sunita Rao',
           'Dr. Vijay Singh', 'Prof. Kavya Iyer', 'Dr. Mohan Das', 'Prof. Leela Nair'][i],
    department: ['Computer Science', 'Electronics', 'Mechanical', 'Computer Science',
                 'Civil', 'Electronics', 'Computer Science', 'Mechanical'][i],
    designation: ['Associate Professor', 'Professor', 'Assistant Professor', 'Professor',
                  'Associate Professor', 'Assistant Professor', 'Professor', 'Associate Professor'][i],
    subjects: Math.floor(Math.random() * 3) + 1,
    experience: Math.floor(Math.random() * 20) + 3,
  }));

  return (
    <DashboardLayout title="Teacher Management">
      <div className="space-y-5">
        <div className="flex justify-end">
          <button className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-primary-700">
            <UserPlus size={16} />
            Add Teacher
          </button>
        </div>

        <div className="rounded-xl bg-white shadow-card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Employee ID</th>
                <th className="px-5 py-3 text-left">Name</th>
                <th className="px-5 py-3 text-left">Department</th>
                <th className="px-5 py-3 text-left">Designation</th>
                <th className="px-5 py-3 text-center">Subjects</th>
                <th className="px-5 py-3 text-center">Exp. (yrs)</th>
                <th className="px-5 py-3 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {teachers.map((t) => (
                <tr key={t.id} className="hover:bg-gray-50">
                  <td className="px-5 py-3 font-mono text-xs text-gray-500">{t.employee_id}</td>
                  <td className="px-5 py-3 font-medium text-gray-800">{t.name}</td>
                  <td className="px-5 py-3 text-gray-600">{t.department}</td>
                  <td className="px-5 py-3 text-gray-600 text-xs">{t.designation}</td>
                  <td className="px-5 py-3 text-center text-gray-600">{t.subjects}</td>
                  <td className="px-5 py-3 text-center text-gray-600">{t.experience}</td>
                  <td className="px-5 py-3">
                    <div className="flex justify-center gap-2">
                      <button className="rounded p-1 text-gray-400 hover:text-primary-600"><Eye size={15} /></button>
                      <button className="rounded p-1 text-gray-400 hover:text-amber-600"><Pencil size={15} /></button>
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
