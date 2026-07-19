import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { GraduationCap, Mail, Lock, Eye, EyeOff } from 'lucide-react';
import toast from 'react-hot-toast';
import { useAuth } from '@/context/AuthContext';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) {
      toast.error('Please fill in all fields.');
      return;
    }
    setIsLoading(true);
    try {
      await login(email, password);
      toast.success('Welcome back!');
      navigate('/');
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Login failed. Please try again.';
      toast.error(msg);
    } finally {
      setIsLoading(false);
    }
  };

  const demoCredentials = [
    { role: 'Admin', email: 'admin@college.edu', password: 'Admin@123' },
    { role: 'Teacher', email: 'teacher@college.edu', password: 'Teacher@123' },
    { role: 'Student', email: 'student@college.edu', password: 'Student@123' },
  ];

  return (
    <div className="flex min-h-screen">
      {/* Left Panel — Branding */}
      <div className="hidden w-1/2 flex-col items-center justify-center bg-gradient-to-br from-primary-700 via-primary-600 to-accent-500 p-12 lg:flex">
        <div className="max-w-md text-center text-white">
          <div className="mx-auto mb-8 flex h-20 w-20 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-sm">
            <GraduationCap size={44} className="text-white" />
          </div>
          <h1 className="mb-4 text-4xl font-bold">AI Smart College</h1>
          <p className="mb-8 text-lg text-blue-100">
            Intelligent management platform powered by Face Recognition,
            Machine Learning, and Generative AI.
          </p>
          <div className="grid grid-cols-2 gap-4 text-left">
            {[
              '🎯 Face Recognition Attendance',
              '🤖 AI Performance Prediction',
              '💬 RAG-powered Chatbot',
              '📊 Real-time Analytics',
              '📚 Complete ERP Modules',
              '🔒 JWT Security',
            ].map((feat) => (
              <div key={feat} className="rounded-lg bg-white/10 px-3 py-2 text-sm backdrop-blur-sm">
                {feat}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Panel — Login Form */}
      <div className="flex w-full items-center justify-center bg-white px-6 lg:w-1/2">
        <div className="w-full max-w-md">
          {/* Mobile logo */}
          <div className="mb-8 flex items-center gap-3 lg:hidden">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary-600">
              <GraduationCap size={22} className="text-white" />
            </div>
            <span className="text-xl font-bold text-gray-800">AI Smart College</span>
          </div>

          <h2 className="mb-2 text-3xl font-bold text-gray-800">Welcome back</h2>
          <p className="mb-8 text-gray-500">Sign in to your account to continue</p>

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email */}
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Email Address
              </label>
              <div className="relative">
                <Mail size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@college.edu"
                  className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-4 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-100"
                  required
                />
              </div>
            </div>

            {/* Password */}
            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label className="text-sm font-medium text-gray-700">Password</label>
                <Link to="/forgot-password" className="text-xs text-primary-600 hover:underline">
                  Forgot password?
                </Link>
              </div>
              <div className="relative">
                <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-lg border border-gray-300 py-3 pl-10 pr-10 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-100"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full rounded-lg bg-primary-600 py-3 text-sm font-semibold text-white transition hover:bg-primary-700 disabled:opacity-60"
            >
              {isLoading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          {/* Demo credentials */}
          <div className="mt-8">
            <p className="mb-3 text-center text-xs font-medium text-gray-500">DEMO CREDENTIALS</p>
            <div className="grid grid-cols-3 gap-2">
              {demoCredentials.map(({ role, email: e, password: p }) => (
                <button
                  key={role}
                  onClick={() => { setEmail(e); setPassword(p); }}
                  className="rounded-lg border border-gray-200 px-2 py-2 text-xs text-gray-600 hover:border-primary-300 hover:bg-primary-50 transition"
                >
                  <div className="font-medium">{role}</div>
                  <div className="mt-0.5 truncate text-gray-400">{e}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
