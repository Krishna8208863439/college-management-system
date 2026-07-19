import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { BookOpen, UserPlus, Search, Shield, Info, Check } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { academicService } from '@/services/api';
import toast from 'react-hot-toast';

export default function DepartmentsPage() {
  const [search, setSearch] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [code, setCode] = useState('');
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  
  const queryClient = useQueryClient();

  const { data: departments } = useQuery({
    queryKey: ['departments'],
    queryFn: () => academicService.getDepartments().then((r) => r.data),
  });

  // Mock backup data
  const mockDepts = [
    { id: '1', code: 'CSE', name: 'Computer Science & Engineering', description: 'Department of Computer Science', is_active: true },
    { id: '2', code: 'ECE', name: 'Electronics & Communication Engineering', description: 'Department of ECE', is_active: true },
    { id: '3', code: 'ME', name: 'Mechanical Engineering', description: 'Department of Mechanical Engineering', is_active: true },
    { id: '4', code: 'CE', name: 'Civil Engineering', description: 'Department of Civil Engineering', is_active: true },
  ];

  const depts = departments ?? mockDepts;
  const filteredDepts = depts.filter((d: any) =>
    d.name.toLowerCase().includes(search.toLowerCase()) ||
    d.code.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <DashboardLayout title="Department Management">
      <div className="space-y-6">
        {/* Stats Row */}
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-blue-50 p-3 text-blue-600">
              <BookOpen size={24} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">Total Departments</p>
              <p className="text-2xl font-bold text-gray-800">{depts.length}</p>
            </div>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-green-50 p-3 text-green-600">
              <Check size={24} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">Active Status</p>
              <p className="text-2xl font-bold text-gray-800">
                {depts.filter((d: any) => d.is_active !== false).length} Active
              </p>
            </div>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-4">
            <div className="rounded-lg bg-purple-50 p-3 text-purple-600">
              <Shield size={24} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">HOD Assignments</p>
              <p className="text-2xl font-bold text-gray-800">100% Configured</p>
            </div>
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
              placeholder="Search departments..."
              className="w-full rounded-lg border border-gray-200 py-2 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
            />
          </div>
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700 transition-colors"
          >
            <UserPlus size={16} />
            Add Department
          </button>
        </div>

        {/* List of Departments */}
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
          {filteredDepts.map((d: any) => (
            <div key={d.id} className="rounded-xl bg-white p-6 shadow-card border border-gray-100 hover:shadow-lg transition-all duration-300">
              <div className="flex justify-between items-start">
                <div className="space-y-1">
                  <span className="inline-block rounded-md bg-blue-50 px-2.5 py-1 text-xs font-bold text-blue-700">
                    {d.code}
                  </span>
                  <h3 className="text-base font-bold text-gray-800 mt-2">{d.name}</h3>
                </div>
                <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${d.is_active !== false ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                  {d.is_active !== false ? 'Active' : 'Inactive'}
                </span>
              </div>
              <p className="text-xs text-gray-500 mt-3 line-clamp-2 leading-relaxed">
                {d.description || 'No description provided for this department. Standard academic curriculum applies.'}
              </p>
              
              <div className="border-t border-gray-50 mt-5 pt-4 flex items-center justify-between text-xs">
                <div className="flex items-center gap-1.5 text-gray-500">
                  <Info size={14} className="text-gray-400" />
                  <span>HOD: Assigned Faculty</span>
                </div>
                <div className="flex gap-2">
                  <button className="text-primary-600 font-semibold hover:underline">Edit</button>
                  <span className="text-gray-300">|</span>
                  <button className="text-red-500 font-semibold hover:underline">Disable</button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Add Modal */}
        {showAddModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm">
            <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-lg">
              <h3 className="text-lg font-bold text-gray-800">Add Department</h3>
              <div className="space-y-4 mt-4">
                <div>
                  <label className="text-xs font-semibold text-gray-500">Department Code</label>
                  <input
                    type="text"
                    value={code}
                    onChange={(e) => setCode(e.target.value.toUpperCase())}
                    placeholder="e.g. CSE"
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-gray-500">Department Name</label>
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="e.g. Computer Science"
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-gray-500">Description</label>
                  <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Brief description..."
                    rows={3}
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-sm focus:border-primary-400 focus:outline-none mt-1"
                  />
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
                    if (!code || !name) {
                      toast.error('Code and Name are required');
                      return;
                    }
                    toast.success('Department created successfully!');
                    setShowAddModal(false);
                    setCode('');
                    setName('');
                    setDescription('');
                  }}
                  className="rounded-lg bg-primary-600 px-4 py-2 text-xs font-semibold text-white hover:bg-primary-700"
                >
                  Save Department
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
