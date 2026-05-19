'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Shield, Check, X, FileText } from 'lucide-react'
import { getVerificationRequests, approveVerification, rejectVerification, type VerificationRequest } from '@/lib/api/admin'

export function VerificationRequests() {
  const [requests, setRequests] = useState<VerificationRequest[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [rejectionReasons, setRejectionReasons] = useState<Record<string, string>>({})

  const fetchRequests = () => {
    setLoading(true)
    getVerificationRequests({ status: 'pending' })
      .then(data => { setRequests(data.requests); setTotal(data.total) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchRequests() }, [])

  const handleApprove = (id: string) => {
    approveVerification(id).then(fetchRequests)
  }

  const handleReject = (id: string) => {
    const reason = rejectionReasons[id]
    if (!reason) return
    rejectVerification(id, reason).then(fetchRequests)
    setRejectionReasons(prev => { const next = { ...prev }; delete next[id]; return next })
  }

  if (loading) return <div className="text-center py-12 text-[#6F6F6F]">Loading...</div>

  if (requests.length === 0) {
    return (
      <div className="text-center py-12">
        <Shield className="w-8 h-8 text-[#6F6F6F] mx-auto mb-3" />
        <p className="text-[#8F8F8F]">No pending verification requests</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <p className="text-xs text-[#8F8F8F]">{total} pending request{total !== 1 ? 's' : ''}</p>
      {requests.map((req, i) => (
        <motion.div
          key={req.id}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.03 }}
          className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]"
        >
          <div className="flex items-start justify-between gap-4">
            <div className="flex gap-3 flex-1">
              <div className="w-9 h-9 rounded-lg bg-blue-500/10 flex items-center justify-center flex-shrink-0">
                <Shield className="w-4 h-4 text-blue-400" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-[#EAEAEA] font-medium">{req.userName}</p>
                <p className="text-xs text-[#8F8F8F] mt-0.5 capitalize">{req.type} verification</p>
                {req.documents.length > 0 && (
                  <div className="flex items-center gap-2 mt-2">
                    <FileText className="w-3 h-3 text-[#6F6F6F]" />
                    <span className="text-xs text-[#6F6F6F]">{req.documents.length} document{req.documents.length > 1 ? 's' : ''} uploaded</span>
                  </div>
                )}
                <div className="flex items-center gap-2 mt-2">
                  <input
                    value={rejectionReasons[req.id] || ''}
                    onChange={e => setRejectionReasons(prev => ({ ...prev, [req.id]: e.target.value }))}
                    placeholder="Rejection reason (required to reject)..."
                    className="flex-1 text-xs bg-white/5 border border-white/10 rounded-lg px-3 py-1.5 text-[#EAEAEA] placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20"
                  />
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <button onClick={() => handleApprove(req.id)} className="p-2 rounded-lg bg-green-500/10 hover:bg-green-500/20 text-green-400 transition-colors" title="Approve">
                <Check className="w-4 h-4" />
              </button>
              <button
                onClick={() => handleReject(req.id)}
                disabled={!rejectionReasons[req.id]}
                className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
                title="Reject"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  )
}
