'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { DollarSign, Check, X, RotateCcw, ChevronLeft, ChevronRight } from 'lucide-react'
import { getPayments, processPayment, type Payment } from '@/lib/api/admin'

const STATUS_BADGES: Record<string, string> = {
  pending: 'bg-yellow-500/10 text-yellow-400',
  completed: 'bg-green-500/10 text-green-400',
  failed: 'bg-red-500/10 text-red-400',
  refunded: 'bg-blue-500/10 text-blue-400',
}

const METHOD_LABELS: Record<string, string> = {
  stripe: 'Stripe',
  paypal: 'PayPal',
  bank: 'Bank Transfer',
  crypto: 'Crypto',
}

export function PaymentTable() {
  const [payments, setPayments] = useState<Payment[]>([])
  const [total, setTotal] = useState(0)
  const [totalRevenue, setTotalRevenue] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const perPage = 20

  const fetchPayments = () => {
    setLoading(true)
    getPayments({ page, status: 'pending' })
      .then(data => { setPayments(data.payments); setTotal(data.total); setTotalRevenue(data.totalRevenue) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchPayments() }, [page])

  const handleAction = (id: string, action: 'approve' | 'refund' | 'fail') => {
    processPayment(id, action).then(fetchPayments)
  }

  const totalPages = Math.ceil(total / perPage)

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-xs text-[#8F8F8F]">{total} transaction{total !== 1 ? 's' : ''}</p>
        <p className="text-sm text-[#EAEAEA] font-semibold">${totalRevenue.toLocaleString()} total</p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-white/[0.06]">
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">User</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Type</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Method</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Amount</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Status</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Date</th>
              <th className="text-right py-3 px-3 text-[#8F8F8F] font-medium">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={7} className="text-center py-12 text-[#6F6F6F]">Loading...</td></tr>
            ) : payments.length === 0 ? (
              <tr><td colSpan={7} className="text-center py-12 text-[#6F6F6F]">No transactions</td></tr>
            ) : (
              payments.map((pmt, i) => (
                <motion.tr
                  key={pmt.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.02 }}
                  className="border-b border-white/[0.03] hover:bg-white/[0.02] transition-colors"
                >
                  <td className="py-3 px-3 text-[#EAEAEA]">{pmt.userName}</td>
                  <td className="py-3 px-3 text-[#8F8F8F] capitalize">{pmt.type.replace('_', ' ')}</td>
                  <td className="py-3 px-3 text-[#8F8F8F]">{METHOD_LABELS[pmt.method] || pmt.method}</td>
                  <td className="py-3 px-3 text-[#EAEAEA] font-mono">${pmt.amount.toFixed(2)}</td>
                  <td className="py-3 px-3">
                    <span className={`text-[11px] px-2 py-0.5 rounded-full font-medium ${STATUS_BADGES[pmt.status] || ''}`}>
                      {pmt.status}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-xs text-[#6F6F6F]">{new Date(pmt.createdAt).toLocaleDateString()}</td>
                  <td className="py-3 px-3 text-right">
                    {pmt.status === 'pending' && (
                      <div className="flex items-center justify-end gap-1">
                        <button onClick={() => handleAction(pmt.id, 'approve')} className="p-1.5 rounded-lg hover:bg-green-500/10 transition-colors" title="Approve">
                          <Check className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-green-400" />
                        </button>
                        <button onClick={() => handleAction(pmt.id, 'fail')} className="p-1.5 rounded-lg hover:bg-red-500/10 transition-colors" title="Fail">
                          <X className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-red-400" />
                        </button>
                      </div>
                    )}
                    {pmt.status === 'completed' && (
                      <button onClick={() => handleAction(pmt.id, 'refund')} className="p-1.5 rounded-lg hover:bg-blue-500/10 transition-colors" title="Refund">
                        <RotateCcw className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-blue-400" />
                      </button>
                    )}
                  </td>
                </motion.tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-3">
          <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page <= 1} className="p-2 rounded-lg bg-white/5 hover:bg-white/10 disabled:opacity-30">
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-sm text-[#8F8F8F]">Page {page} of {totalPages}</span>
          <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page >= totalPages} className="p-2 rounded-lg bg-white/5 hover:bg-white/10 disabled:opacity-30">
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  )
}
