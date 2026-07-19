import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Briefcase, CheckCircle, AlertTriangle, Building, Award, Calendar } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { placementService } from '@/services/api';
import toast from 'react-hot-toast';

export default function StudentPlacementsPage() {
  const [appliedDrives, setAppliedDrives] = useState<string[]>([]);
  const studentCgpa = 7.8; // Mock student's current CGPA

  const { data: drives } = useQuery({
    queryKey: ['student-placement-drives'],
    queryFn: () => placementService.listDrives().then((r) => r.data),
  });

  const mockDrives = [
    { id: 'd-1', company_name: 'Amazon', job_role: 'SDE-1', package_lpa: 24.0, min_cgpa: 7.5, drive_date: '2024-08-15', venue: 'Campus Auditorium' },
    { id: 'd-2', company_name: 'TCS', job_role: 'System Engineer', package_lpa: 7.5, min_cgpa: 6.0, drive_date: '2024-08-20', venue: 'Lab 3' },
    { id: 'd-3', company_name: 'Google', job_role: 'SWE Intern', package_lpa: 30.0, min_cgpa: 8.5, drive_date: '2024-09-02', venue: 'Online test' },
    { id: 'd-4', company_name: 'Wipro', job_role: 'Project Engineer', package_lpa: 6.5, min_cgpa: 5.5, drive_date: '2024-07-28', venue: 'Seminar Hall' },
  ];

  const driveList = drives ?? mockDrives;

  const handleApply = (driveId: string, company: string) => {
    toast.success(`Application submitted for: ${company}!`);
    setAppliedDrives((prev) => [...prev, driveId]);
  };

  return (
    <DashboardLayout title="Placement Drives Console">
      <div className="space-y-6">
        {/* Student Qualification Summary */}
        <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex justify-between items-center max-w-lg">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-indigo-50 p-2.5 text-indigo-600">
              <Award size={22} />
            </div>
            <div>
              <p className="text-xs text-gray-500 font-medium">My Academic GPA</p>
              <p className="text-lg font-bold text-gray-800">{studentCgpa} CGPA</p>
            </div>
          </div>
          <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700">
            ✅ Qualified for most drives
          </span>
        </div>

        {/* Drives Cards Grid */}
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
          {driveList.map((d: any) => {
            const isEligible = studentCgpa >= d.min_cgpa;
            const hasApplied = appliedDrives.includes(d.id);

            return (
              <div key={d.id} className="rounded-xl bg-white p-6 shadow-card border border-gray-100 hover:shadow-md transition-shadow flex flex-col justify-between">
                <div className="space-y-3">
                  <div className="flex justify-between items-start">
                    <div className="flex items-center gap-2">
                      <div className="rounded-lg bg-gray-50 p-2 text-gray-400">
                        <Building size={18} />
                      </div>
                      <div>
                        <h4 className="text-sm font-bold text-gray-800">{d.company_name}</h4>
                        <p className="text-xs text-gray-500">{d.job_role}</p>
                      </div>
                    </div>
                    <span className="text-xs font-bold text-indigo-600 bg-indigo-50 px-2.5 py-1 rounded-md">
                      {d.package_lpa} LPA
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-2 text-xs border-t border-gray-50 pt-3">
                    <div className="text-gray-500 flex items-center gap-1.5">
                      <Calendar size={13} className="text-gray-400" />
                      <span>{d.drive_date}</span>
                    </div>
                    <div className="text-gray-500 flex items-center gap-1.5 justify-end">
                      <span className="font-semibold text-gray-400">Min CGPA:</span>
                      <span className="font-bold text-gray-700">{d.min_cgpa}</span>
                    </div>
                  </div>
                </div>

                <div className="border-t border-gray-50 mt-5 pt-4 flex items-center justify-between">
                  <div className="flex items-center gap-1 text-xs font-semibold">
                    {isEligible ? (
                      <span className="text-green-600 flex items-center gap-1">
                        <CheckCircle size={14} />
                        Eligible
                      </span>
                    ) : (
                      <span className="text-red-500 flex items-center gap-1">
                        <AlertTriangle size={14} />
                        Ineligible
                      </span>
                    )}
                  </div>

                  <button
                    disabled={!isEligible || hasApplied}
                    onClick={() => handleApply(d.id, d.company_name)}
                    className="rounded bg-primary-600 px-4 py-1.5 text-xs font-bold text-white hover:bg-primary-700 disabled:bg-gray-100 disabled:text-gray-400 transition-colors"
                  >
                    {hasApplied ? 'Applied' : 'Apply Now'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </DashboardLayout>
  );
}
