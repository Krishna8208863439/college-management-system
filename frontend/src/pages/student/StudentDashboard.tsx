import { useQuery } from '@tanstack/react-query';
import { Line, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, LineElement,
  PointElement, ArcElement, Title, Tooltip, Legend, Filler,
} from 'chart.js';
import { BookOpen, Calendar, DollarSign, Brain, AlertTriangle, CheckCircle } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { dashboardService } from '@/services/api';

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement, ArcElement, Title, Tooltip, Legend, Filler);

export default function StudentDashboard() {
  const { data } = useQuery({
    queryKey: ['student-dashboard'],
    queryFn: () => dashboardService.student().then((r) => r.data),
  });

  const mockData = {
    overall_attendance_pct: 82.5,
    attendance_summary: [
      { subject: 'Data Structures', percentage: 91 },
      { subject: 'Operating Systems', percentage: 78 },
      { subject: 'Database MGMT', percentage: 85 },
      { subject: 'Computer Networks', percentage: 73 },
      { subject: 'Software Engg', percentage: 88 },
    ],
    ai_prediction: {
      predicted_grade: 'B',
      risk_level: 'medium',
      failure_probability: 0.18,
      predicted_sgpa: 7.8,
      suggestions: [
        '📅 Attendance (78%) in OS needs improvement. Aim for 85%+.',
        '🧪 Quiz performance is below average. Practice more MCQs.',
      ],
    },
    fee_status: { status: 'pending', amount_due: 42500, due_date: '2024-08-31' },
    today_timetable: [
      { time: '09:00 AM', subject: 'Data Structures', room: 'CS-201' },
      { time: '11:00 AM', subject: 'Operating Systems', room: 'CS-301' },
      { time: '02:00 PM', subject: 'Database Lab', room: 'Lab-02' },
    ],
  };

  const d = data ?? mockData;

  const attendanceChartData = {
    labels: d.attendance_summary?.map((s: any) => s.subject?.split(' ')[0]),
    datasets: [{
      data: d.attendance_summary?.map((s: any) => s.percentage),
      backgroundColor: d.attendance_summary?.map((s: any) =>
        s.percentage >= 85 ? '#10b981' : s.percentage >= 75 ? '#f59e0b' : '#ef4444'
      ),
      borderWidth: 0,
    }],
  };

  const pred = d.ai_prediction;
  const riskColor = { low: 'text-green-600', medium: 'text-amber-600', high: 'text-red-600' };

  return (
    <DashboardLayout title="My Dashboard">
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {/* Attendance */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500">Overall Attendance</p>
              <p className="text-3xl font-bold text-gray-800">{d.overall_attendance_pct}%</p>
              <p className={`text-xs font-medium ${d.overall_attendance_pct >= 75 ? 'text-green-600' : 'text-red-500'}`}>
                {d.overall_attendance_pct >= 75 ? '✅ Eligible for exams' : '⚠️ Below minimum'}
              </p>
            </div>
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-100">
              <BookOpen size={22} className="text-blue-600" />
            </div>
          </div>
        </div>

        {/* AI Prediction */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500">Predicted Grade</p>
              <p className="text-3xl font-bold text-gray-800">{pred?.predicted_grade}</p>
              <p className={`text-xs font-medium capitalize ${riskColor[pred?.risk_level as keyof typeof riskColor ?? 'low']}`}>
                {pred?.risk_level} risk
              </p>
            </div>
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-purple-100">
              <Brain size={22} className="text-purple-600" />
            </div>
          </div>
        </div>

        {/* Fee Status */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500">Fee Status</p>
              <p className="text-xl font-bold text-gray-800">₹{d.fee_status?.amount_due?.toLocaleString()}</p>
              <p className="text-xs font-medium text-amber-600 capitalize">
                {d.fee_status?.status} — Due {d.fee_status?.due_date}
              </p>
            </div>
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-amber-100">
              <DollarSign size={22} className="text-amber-600" />
            </div>
          </div>
        </div>

        {/* Today's Classes */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-500">Classes Today</p>
              <p className="text-3xl font-bold text-gray-800">{d.today_timetable?.length}</p>
              <p className="text-xs text-gray-400">Next: {d.today_timetable?.[0]?.time}</p>
            </div>
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-green-100">
              <Calendar size={22} className="text-green-600" />
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Attendance by subject */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <h3 className="mb-4 text-sm font-semibold text-gray-700">Attendance by Subject</h3>
          <Doughnut
            data={attendanceChartData}
            options={{
              responsive: true,
              plugins: { legend: { display: false } },
              cutout: '60%',
            }}
          />
          <ul className="mt-4 space-y-2">
            {d.attendance_summary?.map((s: any) => (
              <li key={s.subject} className="flex items-center justify-between text-xs">
                <span className="text-gray-600 truncate flex-1">{s.subject}</span>
                <span className={`font-semibold ml-2 ${s.percentage >= 85 ? 'text-green-600' : s.percentage >= 75 ? 'text-amber-600' : 'text-red-600'}`}>
                  {s.percentage}%
                </span>
              </li>
            ))}
          </ul>
        </div>

        {/* AI Suggestions */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <div className="mb-4 flex items-center gap-2">
            <Brain size={18} className="text-purple-600" />
            <h3 className="text-sm font-semibold text-gray-700">AI Improvement Tips</h3>
          </div>
          {pred?.suggestions?.map((s: string, i: number) => (
            <div key={i} className="mb-3 rounded-lg bg-purple-50 px-3 py-2.5 text-xs text-gray-700 leading-relaxed">
              {s}
            </div>
          ))}
          <div className="rounded-lg border border-purple-200 px-3 py-2.5 text-center text-xs">
            <p className="text-gray-500">Predicted SGPA</p>
            <p className="text-2xl font-bold text-purple-600">{pred?.predicted_sgpa?.toFixed(1)}</p>
          </div>
        </div>

        {/* Today's Timetable */}
        <div className="rounded-xl bg-white p-5 shadow-card">
          <h3 className="mb-4 text-sm font-semibold text-gray-700">Today's Timetable</h3>
          {d.today_timetable?.length > 0 ? (
            <ul className="space-y-3">
              {d.today_timetable?.map((cls: any, i: number) => (
                <li key={i} className="flex gap-3 rounded-lg bg-gray-50 p-3">
                  <div className="text-center">
                    <p className="text-xs font-semibold text-primary-600">{cls.time}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-800">{cls.subject}</p>
                    <p className="text-xs text-gray-400">Room: {cls.room}</p>
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 text-center py-8">No classes today 🎉</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
