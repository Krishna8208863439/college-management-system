import { useQuery } from '@tanstack/react-query';
import { Bar, Radar } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  RadialLinearScale, PointElement, LineElement, Filler, Title, Tooltip, Legend
} from 'chart.js';
import { Award, TrendingUp, Brain, BookOpen, Star } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';

ChartJS.register(CategoryScale, LinearScale, BarElement, RadialLinearScale, PointElement, LineElement, Filler, Title, Tooltip, Legend);

const mockData = {
  student_name: 'Rahul Sharma',
  cgpa: 7.8,
  rank: 14,
  total_students: 60,
  semester_grades: [
    { sem: 'Sem 1', gpa: 7.2 },
    { sem: 'Sem 2', gpa: 7.6 },
    { sem: 'Sem 3', gpa: 7.8 },
    { sem: 'Sem 4', gpa: 8.1 },
  ],
  subject_scores: [
    { subject: 'Data Structures', score: 82 },
    { subject: 'OS', score: 88 },
    { subject: 'Machine Learning', score: 74 },
    { subject: 'DBMS', score: 78 },
    { subject: 'Software Engg', score: 80 },
    { subject: 'Networks', score: 76 },
  ],
  ai_forecast: {
    predicted_cgpa: 8.3,
    confidence: 84,
    risk_level: 'low',
    suggestion: 'Focus on Machine Learning and DBMS to push overall CGPA to 8.5+. Current trajectory is positive.',
  }
};

export default function ParentPerformancePage() {
  const data = mockData;

  const barData = {
    labels: data.semester_grades.map((s) => s.sem),
    datasets: [{
      label: 'Semester GPA',
      data: data.semester_grades.map((s) => s.gpa),
      backgroundColor: 'rgba(99, 102, 241, 0.7)',
      borderRadius: 8,
      borderSkipped: false,
    }]
  };

  const radarData = {
    labels: data.subject_scores.map((s) => s.subject),
    datasets: [{
      label: 'Score (%)',
      data: data.subject_scores.map((s) => s.score),
      backgroundColor: 'rgba(99, 102, 241, 0.15)',
      borderColor: 'rgb(99, 102, 241)',
      pointBackgroundColor: 'rgb(99, 102, 241)',
      pointRadius: 4,
    }]
  };

  const barOptions = {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { min: 5, max: 10, ticks: { font: { size: 10 } }, grid: { color: 'rgba(0,0,0,0.03)' } },
      x: { ticks: { font: { size: 10 } }, grid: { display: false } }
    }
  };

  const radarOptions = {
    responsive: true,
    scales: {
      r: { min: 50, max: 100, ticks: { font: { size: 9 }, stepSize: 10 }, grid: { color: 'rgba(0,0,0,0.05)' } }
    },
    plugins: { legend: { display: false } }
  };

  return (
    <DashboardLayout title="Academic Performance Report">
      <div className="space-y-6 max-w-5xl">
        {/* Header KPIs */}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          {[
            { label: 'Current CGPA', value: data.cgpa, icon: Award, color: 'text-indigo-500', bg: 'bg-indigo-50' },
            { label: 'Class Rank', value: `#${data.rank}`, icon: Star, color: 'text-amber-500', bg: 'bg-amber-50' },
            { label: 'AI Predicted CGPA', value: data.ai_forecast.predicted_cgpa, icon: Brain, color: 'text-purple-500', bg: 'bg-purple-50' },
            { label: 'Subjects Enrolled', value: data.subject_scores.length, icon: BookOpen, color: 'text-green-500', bg: 'bg-green-50' },
          ].map((stat) => (
            <div key={stat.label} className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-3">
              <div className={`rounded-lg p-2.5 ${stat.bg}`}>
                <stat.icon size={18} className={stat.color} />
              </div>
              <div>
                <p className="text-[10px] text-gray-400 font-bold uppercase">{stat.label}</p>
                <p className="text-xl font-black text-gray-800">{stat.value}</p>
              </div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Bar Chart */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
            <h3 className="text-sm font-bold text-gray-800 mb-4">Semester GPA Progression</h3>
            <Bar data={barData} options={barOptions} />
          </div>

          {/* Radar Chart */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
            <h3 className="text-sm font-bold text-gray-800 mb-4">Subject Performance Profile</h3>
            <Radar data={radarData} options={radarOptions} />
          </div>
        </div>

        {/* AI Forecast Panel */}
        <div className="rounded-xl bg-gradient-to-br from-indigo-600 to-purple-700 p-6 text-white shadow-lg">
          <div className="flex items-start justify-between flex-wrap gap-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-indigo-200 text-xs font-bold uppercase">
                <Brain size={16} />
                AI Academic Forecast Engine
              </div>
              <h3 className="text-lg font-black">Predicted End-Semester CGPA: {data.ai_forecast.predicted_cgpa}</h3>
              <p className="text-sm text-indigo-100 leading-relaxed max-w-xl">{data.ai_forecast.suggestion}</p>
            </div>
            <div className="text-right">
              <p className="text-xs text-indigo-300 font-bold uppercase">Model Confidence</p>
              <p className="text-4xl font-black">{data.ai_forecast.confidence}%</p>
              <span className={`inline-block rounded-full px-3 py-1 text-xs font-bold mt-2 ${
                data.ai_forecast.risk_level === 'low' ? 'bg-green-500/30 text-green-200' : 'bg-red-500/30 text-red-200'
              }`}>
                {data.ai_forecast.risk_level.toUpperCase()} RISK
              </span>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
