import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { DollarSign, CreditCard, Check, Download, AlertTriangle, ArrowRight } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { feeService } from '@/services/api';
import toast from 'react-hot-toast';

export default function StudentFeesPage() {
  const [showCheckout, setShowCheckout] = useState(false);
  const [cardNumber, setCardNumber] = useState('');
  const [expiry, setExpiry] = useState('');
  const [cvv, setCvv] = useState('');
  const [paymentDone, setPaymentDone] = useState(false);
  const [processing, setProcessing] = useState(false);

  const mockInvoices = [
    { id: 'inv-01', amount_due: 167000, due_date: '2024-09-30', status: 'pending', description: 'Semester 4 Tuition & Hostel Fees' }
  ];

  const handlePayment = (e: React.FormEvent) => {
    e.preventDefault();
    if (!cardNumber || !expiry || !cvv) {
      toast.error('Card credentials are required.');
      return;
    }
    setProcessing(true);
    setTimeout(() => {
      setProcessing(false);
      setPaymentDone(true);
      toast.success('Payment sandbox transaction completed successfully!');
    }, 2000);
  };

  return (
    <DashboardLayout title="My Fees & Invoices">
      <div className="space-y-6 max-w-4xl">
        {/* Invoice Summary Card */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100">
          <div className="flex justify-between items-start flex-wrap gap-4">
            <div className="space-y-1">
              <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                paymentDone ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'
              }`}>
                {paymentDone ? 'Paid' : 'Pending Payment'}
              </span>
              <h3 className="text-lg font-bold text-gray-800 mt-2">B.Tech Semester 4 Fee Invoice</h3>
              <p className="text-xs text-gray-400">Invoice Ref: INV-2024-00105</p>
            </div>
            
            <div className="text-right">
              <p className="text-[10px] text-gray-400 font-bold uppercase">Due Amount</p>
              <p className="text-3xl font-black text-gray-800">₹{paymentDone ? '0' : '1,67,000'}</p>
              {!paymentDone && <p className="text-xs text-red-500 font-medium">Due Date: 2024-09-30</p>}
            </div>
          </div>

          <div className="border-t border-gray-50 mt-6 pt-4 flex justify-between items-center flex-wrap gap-3">
            <div className="flex items-center gap-2 text-xs text-gray-500">
              <AlertTriangle size={16} className={paymentDone ? "text-green-500" : "text-amber-500"} />
              <span>{paymentDone ? 'No outstanding fees remaining. Thank you!' : 'Late charges applicable after due date.'}</span>
            </div>
            
            <div className="flex gap-2">
              {paymentDone ? (
                <button
                  onClick={() => toast.success('Downloading official fee receipt PDF...')}
                  className="flex items-center gap-1.5 rounded-lg border border-gray-200 px-4 py-2 text-xs font-semibold text-gray-600 hover:bg-gray-50"
                >
                  <Download size={14} />
                  Download Receipt
                </button>
              ) : (
                <button
                  onClick={() => setShowCheckout(true)}
                  className="flex items-center gap-1.5 rounded-lg bg-primary-600 px-5 py-2 text-xs font-bold text-white hover:bg-primary-700 shadow-md shadow-primary-600/20"
                >
                  Pay Now
                  <ArrowRight size={14} />
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Detailed Breakdown */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
          <h4 className="text-sm font-bold text-gray-800 border-b border-gray-50 pb-3">Invoice Breakdown</h4>
          <div className="divide-y divide-gray-50 text-xs">
            {[
              { item: 'Tuition Fee', amt: 85000 },
              { item: 'Hostel Fee', amt: 60000 },
              { item: 'Transport Fee', amt: 12000 },
              { item: 'Exam Fee', amt: 5000 },
              { item: 'Library Fee', amt: 2000 },
              { item: 'Other Facility Fee', amt: 3000 },
            ].map((f) => (
              <div key={f.item} className="flex justify-between py-3">
                <span className="text-gray-500 font-semibold">{f.item}</span>
                <span className="text-gray-700 font-bold">₹{f.amt.toLocaleString()}</span>
              </div>
            ))}
            <div className="flex justify-between py-4 font-black text-sm text-gray-800">
              <span>Total Receivable Invoice</span>
              <span>₹1,67,000</span>
            </div>
          </div>
        </div>

        {/* Checkout Modal */}
        {showCheckout && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 backdrop-blur-sm">
            <div className="w-full max-w-sm rounded-xl bg-white p-6 shadow-lg space-y-4">
              <div className="flex justify-between items-center border-b border-gray-100 pb-3">
                <h3 className="text-sm font-bold text-gray-800 flex items-center gap-1.5">
                  <CreditCard size={18} className="text-primary-500" />
                  Razorpay Sandbox Checkout
                </h3>
                <button onClick={() => setShowCheckout(false)} className="text-gray-400 hover:text-gray-600 font-bold">×</button>
              </div>

              <form onSubmit={handlePayment} className="space-y-4">
                <div>
                  <label className="text-[10px] text-gray-400 font-bold uppercase">Payable Amount</label>
                  <p className="text-xl font-black text-primary-600 mt-0.5">₹1,67,000</p>
                </div>

                <div>
                  <label className="text-[10px] text-gray-400 font-bold uppercase">Card Number</label>
                  <input
                    type="text"
                    value={cardNumber}
                    onChange={(e) => setCardNumber(e.target.value.replace(/\s?/g, '').replace(/(\d{4})/g, '$1 ').trim())}
                    placeholder="4111 2222 3333 4444"
                    maxLength={19}
                    className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-[10px] text-gray-400 font-bold uppercase">Expiry Date</label>
                    <input
                      type="text"
                      value={expiry}
                      onChange={(e) => setExpiry(e.target.value)}
                      placeholder="MM/YY"
                      maxLength={5}
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1"
                    />
                  </div>
                  <div>
                    <label className="text-[10px] text-gray-400 font-bold uppercase">CVV Code</label>
                    <input
                      type="password"
                      value={cvv}
                      onChange={(e) => setCvv(e.target.value)}
                      placeholder="***"
                      maxLength={3}
                      className="w-full rounded-lg border border-gray-200 py-2 px-3 text-xs focus:border-primary-400 focus:outline-none mt-1"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={processing}
                  className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-green-600 py-2.5 text-xs font-bold text-white hover:bg-green-700 disabled:bg-gray-200 disabled:text-gray-400 shadow-md shadow-green-600/20"
                >
                  {processing ? 'Processing sandbox validation...' : 'Complete Payment'}
                </button>
              </form>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
