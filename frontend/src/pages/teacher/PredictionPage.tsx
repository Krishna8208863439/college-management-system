/**
 * AI Performance Prediction page for teachers.
 * Shows model comparison, batch risk report, and individual student predictions.
 */
import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Bar, Radar } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  RadialLinearScale, PointElement, LineElement, Filler, Title, Tooltip, Legend,
} from 'chart.js';
import { Brain, TrendingUp, AlertTriangle, CheckCircle, RefreshCw } from 'lucide-react';
import toast from 'react-hot-toast';
import { predictionService } from '@/services/api';
import DashboardLayout from '@/components/layout/DashboardLayout';
import type { AIPrediction, RiskLevel } from '@/types';

ChartJS.register(
  CategoryScale, LinearScale, BarElement, RadialLinearScale,
  PointElement, LineElement, Filler, Title, Tooltip, Legend
);

const RISK_CONFIG: Record<RiskLevel, { label: string; color: string; bg: string; icon: React.ReactNode }> = {
  low: { label: 'Low Risk', color: 'text-green-700', bg: 'bg-green-100', icon: <CheckCircle size={16} className="text-green-600" /> },
  medium: { label: 'Medium Risk', color: 'text-amber-700', bg: 'bg-amber-100', icon: <AlertTriangle size={16} className="text-amber-600" /> },
  high: { label: 'High Risk', color: 'text-red-700', bg: 'bg-red-100', icon: <AlertTriangle size={16} className="text-red-600" /> },
};

function PredictionForm({ onResult }: { onResult: (r: AIPrediction) => void }) {
  const [form, setForm] = useState({
    student_id: '',
    semester: 4,
    attendance_pct: 80,
    internal_avg: 65,
    assignment_avg: 70,
    quiz_avg: 68,
    prev_gpa: 7.5,
    participation: 6.0,
  });

  const mutation = useMutation({
    mutationFn: (data: typeof form) => predictionService.predict(data).then((r) => r.data),
    onSuccess: (data) => {
      onResult(data);
      toast.success('Prediction generated!');
    },
    onError: () => toast.error('Prediction failed. Check inputs.'),
  });

  const fields: Array<{ key: keyof typeof form; label: string; min: number; max: number; step: number }> = [
    { key: 'attendance_pct', label: 'Attendance %', min: 0, max: 100, step: 1 },
    { key: 'internal_avg', label: 'Internal Marks (avg)', min: 0, max: 100, step: 1 },
    { key: 'assignment_avg', label: 'Assignment Score (avg)', min: 0, max: 100, step: 1 },
    { key: 'quiz_avg', label: 'Quiz Score (avg)', min: 0, max: 100, step: 1 },
    { key: 'prev_gpa', label: 'Previous GPA', min: 0, max: 10, step: 0.1 },
    { key: 'participation', label: 'Participation Score', min: 0, max: 10, step: 0.5 },
  ];

  return (
    <div className="rounded-xl bg-white p-6 shadow-card">
      <div className="mb-4 flex items-center gap-2">
        <Brain size={20} className="text-purple-600" />
        <h3 className="font-semibold text-gray-800">Run AI Prediction</h3>
      </div>

      <div className="space-y-4">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="mb-1 block text-xs font-medium text-gray-600">Student ID</label>
            <input
              type="text"
              value={form.student_id}
              onChange={(e) => setForm({ ...form, student_id: e.target.value })}
              placeholder="UUID"
              className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm focus:border-primary-400 focus:outline-none"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-gray-600">Semester</label>
            <select
              value={form.semester}
              onChange={(e) => setForm({ ...form, semester: +e.target.value })}
              className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm focus:border-primary-400 focus:outline-none"
            >
              {[1,2,3,4,5,6,7,8].map((s) => (
                <option key={s} value={s}>Semester {s}</option>
              ))}
            </select>
          </div>
        </div>

        {fields.map(({ key, label, min, max, step }) => (
          <div key={key}>
            <div className="mb-1 flex justify-between">
              <label className="text-xs font-medium text-gray-600">{label}</label>
              <span className="text-xs font-semibold text-primary-600">
                {form[key]}{key.includes('gpa') || key === 'participation' ? '' : '%'}
              </span>
            </div>
            <input
              type="range"
              min={min}
              max={max}
              step={step}
              value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: parseFloat(e.target.value) })}
              className="w-full accent-primary-600"
            />
            <div className="flex justify-between text-xs text-gray-400">
              <span>{min}</span>
              <span>{max}</span>
            </div>
          </div>
        ))}

        <button
          onClick={() => mutation.mutate(form)}
          disabled={mutation.isPending || !form.student_id}
          className="w-full rounded-lg bg-purple-600 py-3 text-sm font-semibold text-white hover:bg-purple-700 disabled:opacity-50 transition"
        >
          {mutation.isPending ? (
            <span className="flex items-center justify-center gap-2">
              <RefreshCw size={14} className="animate-spin" />
              Predicting...
            </span>
          ) : (
            '🤖 Run AI Prediction'
          )}
        </button>
      </div>
    </div>
  );
}

function PredictionResult({ prediction }: { prediction: AIPrediction }) {
  const risk = RISK_CONFIG[prediction.risk_level ?? 'low'];

  const radarData = {
    labels: ['Attendance', 'Internal', 'Assignment', 'Quiz', 'GPA', 'Participation'],
    datasets: [{
      label: 'Student Performance',
      data: [
        prediction.attendance_pct ?? 0,
        (prediction.internal_avg ?? 0),
        (prediction.assignment_avg ?? 0),
        (prediction.quiz_avg ?? 0),
        (prediction.prev_gpa ?? 0) * 10,
        (prediction.participation ?? 0) * 10,
      ],
      backgroundColor: 'rgba(139, 92, 246, 0.2)',
      borderColor: '#8b5cf6',
      pointBackgroundColor: '#8b5cf6',
    }],
  };

  return (
    <div className="rounded-xl bg-white p-6 shadow-card space-y-5">
      {/* Grade & Risk */}
      <div className="grid grid-cols-3 gap-4">
        <div className="rounded-xl bg-primary-50 p-4 text-center">
          <p className="text-3xl font-bold text-primary-700">{prediction.predicted_grade}</p>
          <p className="text-xs text-gray-500 mt-1">Predicted Grade</p>
        </div>
        <div className={`rounded-xl ${risk.bg} p-4 text-center`}>
          <div className="flex justify-center mb-1">{risk.icon}</div>
          <p className={`font-bold ${risk.color}`}>{risk.label}</p>
          <p className="text-xs text-gray-500 mt-1">Risk Level</p>
        </div>
        <div className="rounded-xl bg-orange-50 p-4 text-center">
          <p className="text-2xl font-bold text-orange-700">
            {(prediction.failure_probability * 100).toFixed(0)}%
          </p>
          <p className="text-xs text-gray-500 mt-1">Failure Probability</p>
        </div>
      </div>

      {/* SGPA & Confidence */}
      <div className="grid grid-cols-2 gap-4">
        <div className="rounded-lg bg-gray-50 p-3">
          <p className="text-xs text-gray-500">Predicted SGPA</p>
          <p className="text-xl font-bold text-gray-800">{prediction.predicted_sgpa?.toFixed(1)}</p>
        </div>
        <div className="rounded-lg bg-gray-50 p-3">
          <p className="text-xs text-gray-500">Model Accuracy</p>
          <p className="text-xl font-bold text-gray-800">{prediction.model_accuracy}%</p>
          <p className="text-xs text-gray-400">{prediction.model_used?.replace('_', ' ')}</p>
        </div>
      </div>

      {/* Radar chart */}
      <div>
        <h4 className="mb-3 text-xs font-semibold text-gray-600">Performance Radar</h4>
        <Radar
          data={radarData}
          options={{
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { r: { min: 0, max: 100, ticks: { display: false } } },
          }}
        />
      </div>

      {/* Suggestions */}
      {prediction.suggestions && prediction.suggestions.length > 0 && (
        <div>
          <h4 className="mb-2 text-xs font-semibold text-gray-600">
            💡 Improvement Suggestions
          </h4>
          <ul className="space-y-2">
            {prediction.suggestions.map((s, i) => (
              <li key={i} className="rounded-lg bg-blue-50 px-3 py-2 text-xs text-gray-700">
                {s}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default function PredictionPage() {
  const [prediction, setPrediction] = useState<AIPrediction | null>(null);

  const { data: modelComparison } = useQuery({
    queryKey: ['model-comparison'],
    queryFn: () => predictionService.compareModels().then((r) => r.data),
  });

  const modelBarData = modelComparison ? {
    labels: Object.keys(modelComparison.models ?? {}).map((k) => k.replace('_', ' ')),
    datasets: [{
      label: 'Accuracy %',
      data: Object.values(modelComparison.models ?? {}).map((m: any) => m.accuracy),
      backgroundColor: (ctx: any) =>
        modelComparison.best_model === Object.keys(modelComparison.models)[ctx.dataIndex]
          ? '#8b5cf6' : '#c4b5fd',
      borderRadius: 6,
    }],
  } : null;

  return (
    <DashboardLayout title="AI Performance Prediction">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Left: Form */}
        <div className="space-y-6">
          <PredictionForm onResult={setPrediction} />

          {/* Model Comparison */}
          {modelBarData && (
            <div className="rounded-xl bg-white p-6 shadow-card">
              <div className="mb-4 flex items-center gap-2">
                <TrendingUp size={18} className="text-primary-600" />
                <h3 className="font-semibold text-gray-800">ML Model Comparison</h3>
              </div>
              <p className="mb-4 text-xs text-gray-500">
                Best model: <span className="font-medium text-purple-600">
                  {modelComparison?.best_model?.replace('_', ' ')}
                </span>
              </p>
              <Bar
                data={modelBarData}
                options={{
                  responsive: true,
                  plugins: { legend: { display: false } },
                  scales: {
                    y: { min: 70, max: 100, grid: { color: '#f3f4f6' } },
                    x: { grid: { display: false } },
                  },
                }}
              />
            </div>
          )}
        </div>

        {/* Right: Result */}
        <div>
          {prediction ? (
            <PredictionResult prediction={prediction as any} />
          ) : (
            <div className="flex h-full items-center justify-center rounded-xl border-2 border-dashed border-gray-200 bg-gray-50">
              <div className="text-center">
                <Brain size={48} className="mx-auto mb-3 text-gray-300" />
                <p className="text-sm font-medium text-gray-500">
                  Fill in student data and run prediction
                </p>
                <p className="mt-1 text-xs text-gray-400">
                  AI will analyze 6 factors to predict performance
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
