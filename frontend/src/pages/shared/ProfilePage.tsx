import DashboardLayout from '@/components/layout/DashboardLayout';
import { useAuth } from '@/context/AuthContext';
import { UserCircle, Mail, Shield } from 'lucide-react';

export default function ProfilePage() {
  const { user } = useAuth();
  return (
    <DashboardLayout title="My Profile">
      <div className="max-w-2xl">
        <div className="rounded-xl bg-white p-8 shadow-card">
          <div className="flex items-center gap-6 mb-6">
            <div className="flex h-20 w-20 items-center justify-center rounded-full bg-primary-100">
              <UserCircle size={48} className="text-primary-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-800">{user?.email?.split('@')[0]}</h2>
              <p className="text-gray-500 capitalize">{user?.role}</p>
            </div>
          </div>
          <div className="space-y-4">
            <div className="flex items-center gap-3 rounded-lg bg-gray-50 px-4 py-3">
              <Mail size={18} className="text-gray-400" />
              <div>
                <p className="text-xs text-gray-500">Email</p>
                <p className="text-sm font-medium">{user?.email}</p>
              </div>
            </div>
            <div className="flex items-center gap-3 rounded-lg bg-gray-50 px-4 py-3">
              <Shield size={18} className="text-gray-400" />
              <div>
                <p className="text-xs text-gray-500">Role</p>
                <p className="text-sm font-medium capitalize">{user?.role}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
