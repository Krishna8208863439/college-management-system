import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { DollarSign, Download, AlertTriangle, CheckCircle, ArrowRight, FileText } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { feeService } from '@/services/api';
import toast from 'react-hot-toast';

export default function ParentFeesPage() {
  const childStudentId = 'STU-2024-001';

  const { data: invoices } = useQuery({
    queryKey: ['parent-child-fees', childStudentId],
    queryFn: () => feeService.getStudentInvoices(childStudentId).then((r) => r.data),
  });

  const mockInvoices = [
    { id: 'INV-2024-0105', description: 'Semester 4 Tuition & Hostel Fees', amount_due: 167000, due_date: '2024-09-30', status: 'pending' },
    { id: 'INV-2024-0064', description: 'Semester 3 Tuition Fees', amount_due: 85000, due_date: '2024-03-15', status: 'paid', paid_on: '2024-03-10' },
    { id: 'INV-2024-0021', description: 'Semester 2 Fees', amount_due: 80000, due_date: '2023-09-20', status: 'paid', paid_on: '2023-09-18' },
  ];

  const list = invoices ?? mockInvoices;
  const pendingTotal = list.filter((i: any) => i.status === 'pending').reduce((acc: number, i: any) => acc + i.amount_due, 0);
  const paidTotal = list.filter((i: any) => i.status === 'paid').reduce((acc: number, i: any) => acc + i.amount_due, 0);

  return (
    <DashboardLayout title="Child Fee Balances">
      <div className="space-y-6 max-w-4xl">
        {/* Summary KPIs */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          {[
            { label: 'Outstanding Balance', value: `₹${pendingTotal.toLocaleString()}`, color: 'text-red-600', bg: 'bg-red-50', icon: AlertTriangle },
            { label: 'Total Paid', value: `₹${paidTotal.toLocaleString()}`, color: 'text-green-600', bg: 'bg-green-50', icon: CheckCircle },
            { label: 'Total Invoices', value: list.length, color: 'text-indigo-600', bg: 'bg-indigo-50', icon: FileText },
          ].map((s) => (
            <div key={s.label} className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex items-center gap-3">
              <div className={`rounded-lg p-2.5 ${s.bg}`}>
                <s.icon size={18} className={s.color} />
              </div>
              <div>
                <p className="text-[10px] text-gray-400 font-bold uppercase">{s.label}</p>
                <p className="text-xl font-black text-gray-800">{s.value}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Pending Alert */}
        {pendingTotal > 0 && (
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 flex items-start gap-3">
            <AlertTriangle size={18} className="text-amber-500 mt-0.5 shrink-0" />
            <div className="flex-1">
              <p className="text-sm font-bold text-amber-800">Outstanding Fee Reminder</p>
              <p className="text-xs text-amber-600 mt-0.5">
                A total of ₹{pendingTotal.toLocaleString()} is pending payment. Please ensure timely payment to avoid late fee penalties.
              </p>
            </div>
            <button
              onClick={() => toast('Please use the student fee portal to process the payment.', { icon: '💳' })}
              className="flex items-center gap-1 rounded-lg bg-amber-500 px-3 py-1.5 text-xs font-bold text-white hover:bg-amber-600 shrink-0"
            >
              Pay Now <ArrowRight size={12} />
            </button>
          </div>
        )}

        {/* Invoice List */}
        <div className="rounded-xl bg-white shadow-card border border-gray-100 overflow-hidden">
          <div className="border-b border-gray-50 px-6 py-4">
            <h3 className="text-sm font-bold text-gray-800">Invoice History</h3>
          </div>
          <div className="divide-y divide-gray-50">
            {list.map((inv: any) => (
              <div key={inv.id} className="flex items-center justify-between px-6 py-4 hover:bg-gray-50/50 transition-colors">
                <div className="space-y-0.5">
                  <p className="text-xs font-bold text-gray-800">{inv.description}</p>
                  <p className="text-[10px] text-gray-400 font-mono">{inv.id}</p>
                  <p className="text-[10px] text-gray-400">Due: {inv.due_date}</p>
                </div>
                <div className="flex items-center gap-4 text-right">
                  <div>
                    <p className="text-sm font-black text-gray-800">₹{inv.amount_due.toLocaleString()}</p>
                    <span className={`rounded-full px-2 py-0.5 text-[9px] font-bold uppercase ${
                      inv.status === 'paid' ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'
                    }`}>
                      {inv.status}
                    </span>
                  </div>
                  {inv.status === 'paid' && (
                    <button
                      onClick={() => toast.success(`Downloading receipt for ${inv.id}...`)}
                      className="flex items-center gap-1 rounded-lg border border-gray-200 px-2 py-1.5 text-[10px] font-semibold text-gray-500 hover:bg-gray-100 transition-colors"
                    >
                      <Download size={11} />
                      Receipt
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
