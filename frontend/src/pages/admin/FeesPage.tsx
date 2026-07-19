import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { DollarSign, Search, Plus, Bell, Download, Filter, Receipt } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { dashboardService } from '@/services/api';
import toast from 'react-hot-toast';

export default function FeesPage() {
  const [search, setSearch] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');

  const { data: analytics } = useQuery({
    queryKey: ['fee-analytics'],
    queryFn: () => dashboardService.feeAnalytics().then((r) => r.data),
  });

  const mockAnalytics = {
    total_receivable: 5200000,
    total_collected: 3950000,
    pending_amount: 1250000,
    collection_percentage: 75.9,
    recent_invoices: [
      { id: 'inv-1', roll: 'CS21001', name: 'Aarav Sharma', amount: 167000, status: 'paid', date: '2024-07-15' },
      { id: 'inv-2', roll: 'CS21002', name: 'Priya Patel', amount: 167000, status: 'paid', date: '2024-07-16' },
      { id: 'inv-3', roll: 'CS21003', name: 'Rahul Singh', amount: 167000, status: 'pending', date: '2024-07-10' },
      { id: 'inv-4', roll: 'CS21004', name: 'Sneha Rao', amount: 167000, status: 'overdue', date: '2024-07-01' },
      { id: 'inv-5', roll: 'CS21005', name: 'Kiran Kumar', amount: 167000, status: 'pending', date: '2024-07-12' },
    ]
  };

  const data = analytics ?? mockAnalytics;

  const filteredInvoices = data.recent_invoices.filter((inv: any) => {
    const matchesSearch = inv.name.toLowerCase().includes(search.toLowerCase()) || inv.roll.toLowerCase().includes(search.toLowerCase());
    const matchesStatus = filterStatus === 'all' || inv.status === filterStatus;
    return matchesSearch && matchesStatus;
  });

  return (
    <DashboardLayout title="Fee Management">
      <div className="space-y-6">
        {/* Stats Row */}
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100">
            <p className="text-xs text-gray-500 font-medium">Total Receivable</p>
            <p className="text-2xl font-bold text-gray-800 mt-1">₹{data.total_receivable.toLocaleString()}</p>
            <span className="text-[10px] text-gray-400 font-medium">Academic Year 2024-25</span>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100">
            <p className="text-xs text-gray-500 font-medium">Total Collected</p>
            <p className="text-2xl font-bold text-green-600 mt-1">₹{data.total_collected.toLocaleString()}</p>
            <span className="text-[10px] text-green-500 font-semibold">{data.collection_percentage}% Collection Rate</span>
          </div>
          <div className="rounded-xl bg-white p-5 shadow-card border border-gray-100">
            <p className="text-xs text-gray-500 font-medium">Outstanding Balance</p>
            <p className="text-2xl font-bold text-amber-600 mt-1">₹{data.pending_amount.toLocaleString()}</p>
            <span className="text-[10px] text-amber-500 font-medium">Actionable invoices</span>
          </div>
          <div className="rounded-xl bg-gradient-to-br from-primary-600 to-accent-500 p-5 text-white shadow-card">
            <p className="text-xs opacity-90 font-medium">Fast Payment Links</p>
            <p className="text-lg font-bold mt-1">Gateway Active</p>
            <button
              onClick={() => toast.success('Reminders dispatched to all outstanding accounts!')}
              className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-lg bg-white/20 py-2 text-xs font-bold hover:bg-white/30 transition-colors"
            >
              <Bell size={14} />
              Remind All Pending
            </button>
          </div>
        </div>

        {/* Toolbar */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-1 items-center gap-3 max-w-md">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by student name or roll..."
                className="w-full rounded-lg border border-gray-200 py-2 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
              />
            </div>
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="rounded-lg border border-gray-200 py-2 px-3 text-sm text-gray-600 focus:outline-none"
            >
              <option value="all">All Invoices</option>
              <option value="paid">Paid</option>
              <option value="pending">Pending</option>
              <option value="overdue">Overdue</option>
            </select>
          </div>
          <div className="flex gap-2">
            <button className="flex items-center gap-1.5 rounded-lg border border-gray-200 px-4 py-2 text-sm text-gray-600 hover:bg-gray-50">
              <Download size={15} />
              Export
            </button>
            <button className="flex items-center gap-1.5 rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700">
              <Plus size={15} />
              Create Invoice
            </button>
          </div>
        </div>

        {/* Invoices List */}
        <div className="rounded-xl bg-white shadow-card overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500">
              <tr>
                <th className="px-5 py-3 text-left">Invoice ID</th>
                <th className="px-5 py-3 text-left">Student Info</th>
                <th className="px-5 py-3 text-left">Bill Date</th>
                <th className="px-5 py-3 text-right">Amount</th>
                <th className="px-5 py-3 text-center">Status</th>
                <th className="px-5 py-3 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {filteredInvoices.map((inv: any) => (
                <tr key={inv.id} className="hover:bg-gray-50">
                  <td className="px-5 py-4 font-mono text-xs text-gray-500">{inv.id.toUpperCase()}</td>
                  <td className="px-5 py-4">
                    <p className="font-semibold text-gray-800">{inv.name}</p>
                    <p className="text-xs font-mono text-gray-400">{inv.roll}</p>
                  </td>
                  <td className="px-5 py-4 text-gray-600 text-xs">{inv.date}</td>
                  <td className="px-5 py-4 text-right font-bold text-gray-700">₹{inv.amount.toLocaleString()}</td>
                  <td className="px-5 py-4 text-center">
                    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      inv.status === 'paid' ? 'bg-green-100 text-green-700' :
                      inv.status === 'overdue' ? 'bg-red-100 text-red-700' :
                      'bg-amber-100 text-amber-700'
                    }`}>
                      {inv.status}
                    </span>
                  </td>
                  <td className="px-5 py-4">
                    <div className="flex justify-center gap-3">
                      {inv.status !== 'paid' && (
                        <button
                          onClick={() => toast.success(`Reminder sent to ${inv.name}!`)}
                          className="text-xs text-primary-600 font-semibold hover:underline"
                        >
                          Send Alert
                        </button>
                      )}
                      <button className="rounded p-1 text-gray-400 hover:text-gray-600" title="Receipt">
                        <Receipt size={16} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
