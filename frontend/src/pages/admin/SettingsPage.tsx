import { useState } from 'react';
import { Settings, Shield, Bell, RefreshCw, Cpu, Database, Save } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import toast from 'react-hot-toast';

export default function SettingsPage() {
  const [faceConfidence, setFaceConfidence] = useState(0.85);
  const [passPct, setPassPct] = useState(40);
  const [warnAtt, setWarnAtt] = useState(75);
  const [smsToggled, setSmsToggled] = useState(true);
  const [emailToggled, setEmailToggled] = useState(true);
  const [backupFreq, setBackupFreq] = useState('6h');

  const handleSave = () => {
    toast.success('System configurations updated successfully!');
  };

  return (
    <DashboardLayout title="System Configurations">
      <div className="space-y-6 max-w-4xl">
        {/* Settings Grid */}
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {/* AI Model configurations */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
              <Cpu size={18} className="text-purple-600" />
              AI & Computer Vision Engines
            </h3>
            
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <span className="text-gray-500 font-semibold">Face Matching Confidence Threshold</span>
                <span className="text-purple-600 font-bold font-mono">{(faceConfidence * 100).toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="0.5"
                max="0.99"
                step="0.01"
                value={faceConfidence}
                onChange={(e) => setFaceConfidence(parseFloat(e.target.value))}
                className="w-full h-1.5 bg-gray-100 rounded-lg appearance-none cursor-pointer accent-purple-600 focus:outline-none"
              />
              <p className="text-[10px] text-gray-400">Higher confidence reduces duplicate marking errors but requires stronger lighting conditions.</p>
            </div>

            <div className="space-y-2 pt-2">
              <div className="flex justify-between items-center text-xs">
                <span className="text-gray-500 font-semibold">Academic Minimum Passing Marks</span>
                <span className="text-primary-600 font-bold font-mono">{passPct}%</span>
              </div>
              <input
                type="range"
                min="30"
                max="60"
                step="5"
                value={passPct}
                onChange={(e) => setPassPct(parseInt(e.target.value))}
                className="w-full h-1.5 bg-gray-100 rounded-lg appearance-none cursor-pointer accent-primary-600 focus:outline-none"
              />
            </div>
          </div>

          {/* Warning systems */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
              <Bell size={18} className="text-red-500" />
              Absenteeism Alert Triggers
            </h3>
            
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <span className="text-gray-500 font-semibold">Attendance Warning Limit</span>
                <span className="text-red-500 font-bold font-mono">{warnAtt}%</span>
              </div>
              <input
                type="range"
                min="60"
                max="85"
                step="5"
                value={warnAtt}
                onChange={(e) => setWarnAtt(parseInt(e.target.value))}
                className="w-full h-1.5 bg-gray-100 rounded-lg appearance-none cursor-pointer accent-red-500 focus:outline-none"
              />
              <p className="text-[10px] text-gray-400">Triggers parent warning notifications when student attendance rates drop below this threshold.</p>
            </div>

            <div className="pt-2 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500 font-semibold">Dispatch SMS Notifications</span>
                <input
                  type="checkbox"
                  checked={smsToggled}
                  onChange={(e) => setSmsToggled(e.target.checked)}
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-500 font-semibold">Dispatch Email Summaries</span>
                <input
                  type="checkbox"
                  checked={emailToggled}
                  onChange={(e) => setEmailToggled(e.target.checked)}
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Database and Backup settings */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
          <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
            <Database size={18} className="text-emerald-500" />
            Database Backup & Recovery
          </h3>
          
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="space-y-1">
              <p className="text-xs text-gray-600 font-semibold">Automatic Database Backups Frequency</p>
              <p className="text-[10px] text-gray-400">Select how often PostgreSQL and MongoDB dump schemas should save to AWS S3 storage buckets.</p>
            </div>
            <select
              value={backupFreq}
              onChange={(e) => setBackupFreq(e.target.value)}
              className="rounded-lg border border-gray-200 py-1.5 px-3 text-xs text-gray-600 focus:outline-none bg-gray-50 font-bold"
            >
              <option value="6h">Every 6 Hours</option>
              <option value="12h">Every 12 Hours</option>
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
            </select>
          </div>
          
          <div className="border-t border-gray-50 mt-4 pt-4 flex gap-3 flex-wrap">
            <button
              onClick={() => toast.loading('Initiating instant backup...')}
              className="flex items-center gap-1.5 rounded-lg border border-gray-200 px-4 py-2 text-xs font-semibold text-gray-600 hover:bg-gray-50"
            >
              <RefreshCw size={14} />
              Backup Now
            </button>
            <button
              onClick={() => toast.success('Database rollback successful!')}
              className="flex items-center gap-1.5 rounded-lg border border-red-200 px-4 py-2 text-xs font-semibold text-red-600 hover:bg-red-50"
            >
              <Shield size={14} />
              Restore Rollback Point
            </button>
          </div>
        </div>

        {/* Save Bar */}
        <div className="flex justify-end pt-4">
          <button
            onClick={handleSave}
            className="flex items-center gap-2 rounded-lg bg-primary-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-primary-700 shadow-md shadow-primary-600/25 transition-all"
          >
            <Save size={16} />
            Save Configurations
          </button>
        </div>
      </div>
    </DashboardLayout>
  );
}
