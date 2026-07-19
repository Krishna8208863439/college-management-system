import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Briefcase, Search, Plus, Calendar, Star, Users, Eye } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { placementService } from '@/services/api';
import toast from 'react-hot-toast';

export default function PlacementsPage() {
  const [search, setSearch] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [company, setCompany] = useState('');
  const [role, setRole] = useState('');
  const [packageLpa, setPackageLpa] = useState('');
  const [minCgpa, setMinCgpa] = useState('6.0');

  const { data: drives } = useQuery({
    queryKey: ['placement-drives'],
    queryFn: () => placementService.listDrives().then((r) => r.data),
  });

  const mockDrives = [
    { id: '1', company_name: 'Amazon', job_role: 'SDE-1', package_lpa: 24.0, min_cgpa: 7.5, status: 'upcoming', drive_date: '2024-08-15', venue: 'Campus Auditorium' },
    { id: '2', company_name: 'TCS', job_role: 'System Engineer', package_lpa: 7.5, min_cgpa: 6.0, status: 'upcoming', drive_date: '2024-08-20', venue: 'Lab 3' },
    { id: '3', company_name: 'Wipro', job_role: 'Project Engineer', package_lpa: 6.5, min_cgpa: 5.5, status: 'ongoing', drive_date: '2024-07-28', venue: 'Seminar Hall' },
    { id: '4', company_name: 'Accenture', job_role: 'Analyst', package_lpa: 8.0, min_cgpa: 6.0, status: 'completed', drive_date: '2024-07-10', venue: 'Online' },
  ];

  const driveList = drives ?? mockDrives;
  const filteredDrives = driveList.filter((d: any) =>
    d.company_name.toLowerCase().includes(search.toLowerCase()) ||
    d.job_role.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <DashboardLayout title="Placements Portal">
      <div className="space-y-6">
        {/* Stats Section */}
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-indigo-50 p-3 text-indigo-600">
              <Briefcase size={22} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">Recruitment Drives</p>
              <p className="text-xl font-bold text-gray-800">{driveList.length}</p>
            </div>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-amber-50 p-3 text-amber-600">
              <Star size={22} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">Highest Package</p>
              <p className="text-xl font-bold text-amber-600">24.0 LPA</p>
            </div>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-green-50 p-3 text-green-600">
              <Users size={22} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">Average Package</p>
              <p className="text-xl font-bold text-gray-800">8.2 LPA</p>
            </div>
          </div>
          <div className="rounded-xl bg-gradient-to-br from-indigo-600 to-primary-500 p-5 text-white shadow-card">
            <p className="text-xs opacity-90 font-medium font-semibold">Drive Coordinations</p>
            <p className="text-lg font-bold mt-1">Status: Ready</p>
            <button
              onClick={() => setShowAddModal(true)}
              className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-lg bg-white/20 py-2 text-xs font-bold hover:bg-white/30 transition-colors"
            >
              <Plus size={14} />
              Schedule New Drive
            </button>
          </div>
        </div>

        {/* Toolbar */}
        <div className="flex items-center justify-between gap-4">
          <div className="relative flex-1 max-w-xs">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search companies or roles..."
              className="w-full rounded-lg border border-gray-200 py-2 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
            />
          </div>
        </div>

        {/* Drives Table */}
        <div className="rounded-xl bg-white shadow-card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Company</th>
                <th className="px-5 py-3 text-left">Job Role</th>
                <th className="px-5 py-3 text-center">Package (LPA)</th>
                <th className="px-5 py-3 text-center">Min. CGPA</th>
                <th className="px-5 py-3 text-center">Drive Date</th>
                <th className="px-5 py-3 text-center">Status</th>
                <th className="px-5 py-3 text-center">Applicants</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {filteredDrives.map((d: any) => (
                <tr key={d.id} className="hover:bg-gray-50">
                  <td className="px-5 py-4 font-semibold text-gray-800">{d.company_name}</td>
                  <td className="px-5 py-4 text-gray-600">{d.job_role}</td>
                  <td className="px-5 py-4 text-center font-bold text-gray-700">{d.package_lpa} LPA</td>
                  <td className="px-5 py-4 text-center text-gray-600">{d.min_cgpa}</td>
                  <td className="px-5 py-4 text-center text-xs text-gray-500">{d.drive_date}</td>
                  <td className="px-5 py-4 text-center">
                    <span className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                      d.status === 'completed' ? 'bg-gray-100 text-gray-600' :
                      d.status === 'ongoing' ? 'bg-green-100 text-green-700' :
                      'bg-indigo-100 text-indigo-700'
                    }`}>
                      {d.status}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-center">
                    <button
                      onClick={() => toast.success(`Viewing candidates list for ${d.company_name}...`)}
                      className="inline-flex items-center gap-1 text-xs text-primary-600 font-semibold hover:underline"
                    >
                      <Eye size={12} />
                      Candidates
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Schedule Drive Modal */}
        {showAddModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm">
            <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-lg">
              <h3 className="text-lg font-bold text-gray-800 font-bold">Schedule Placement Drive</h3>
              <div className="space-y-4 mt-4">
                <div>
                  <label className="text-xs font-semibold text-gray-500">Company Name</label>
                  <input
                    type="text"
                    value={company}
                    onChange={(e) => setCompany(e.target.value)}
                    placeholder="e.g. Google"
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-gray-500">Job Designation</label>
                  <input
                    type="text"
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                    placeholder="e.g. Software Development Engineer"
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs font-semibold text-gray-500">Package (LPA)</label>
                    <input
                      type="number"
                      value={packageLpa}
                      onChange={(e) => setPackageLpa(e.target.value)}
                      placeholder="e.g. 12"
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-gray-500">Minimum CGPA</label>
                    <input
                      type="number"
                      step="0.1"
                      value={minCgpa}
                      onChange={(e) => setMinCgpa(e.target.value)}
                      placeholder="e.g. 6.5"
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                    />
                  </div>
                </div>
              </div>
              <div className="mt-6 flex justify-end gap-3">
                <button
                  onClick={() => setShowAddModal(false)}
                  className="rounded-lg border border-gray-200 px-4 py-2 text-xs font-semibold text-gray-600 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={() => {
                    if (!company || !role || !packageLpa) {
                      toast.error('All fields are required');
                      return;
                    }
                    toast.success('Placement drive scheduled successfully!');
                    setShowAddModal(false);
                    setCompany('');
                    setRole('');
                    setPackageLpa('');
                    setMinCgpa('6.0');
                  }}
                  className="rounded-lg bg-primary-600 px-4 py-2 text-xs font-semibold text-white hover:bg-primary-700"
                >
                  Confirm Drive
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
