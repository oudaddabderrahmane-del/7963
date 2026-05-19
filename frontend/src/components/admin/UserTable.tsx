'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Search, Shield, Ban, Trash2, ChevronLeft, ChevronRight } from 'lucide-react'
import { getUsers, updateUserStatus, deleteUser, type AdminUser } from '@/lib/api/admin'

const ROLE_BADGES: Record<string, string> = {
  admin: 'bg-purple-500/10 text-purple-400',
  rider: 'bg-blue-500/10 text-blue-400',
  company: 'bg-green-500/10 text-green-400',
  fan: 'bg-white/5 text-[#8F8F8F]',
}

const STATUS_BADGES: Record<string, string> = {
  active: 'bg-green-500/10 text-green-400',
  suspended: 'bg-yellow-500/10 text-yellow-400',
  banned: 'bg-red-500/10 text-red-400',
  pending_verification: 'bg-blue-500/10 text-blue-400',
}

export function UserTable() {
  const [users, setUsers] = useState<AdminUser[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const perPage = 20

  const fetchUsers = () => {
    setLoading(true)
    getUsers({ page, search: search || undefined })
      .then(data => { setUsers(data.users); setTotal(data.total) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchUsers() }, [page])

  const handleStatusChange = (userId: string, status: string) => {
    updateUserStatus(userId, status).then(fetchUsers)
  }

  const handleDelete = (userId: string) => {
    if (confirm('Delete this user? This action cannot be undone.')) {
      deleteUser(userId).then(fetchUsers)
    }
  }

  const totalPages = Math.ceil(total / perPage)

  return (
    <div className="space-y-4">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#6F6F6F]" />
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') { setPage(1); fetchUsers() } }}
          placeholder="Search users by name, email..."
          className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white/5 border border-white/10 text-sm text-[#EAEAEA] placeholder:text-[#6F6F6F] focus:outline-none focus:border-white/20"
        />
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-white/[0.06]">
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">User</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Role</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Status</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Followers</th>
              <th className="text-left py-3 px-3 text-[#8F8F8F] font-medium">Joined</th>
              <th className="text-right py-3 px-3 text-[#8F8F8F] font-medium">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={6} className="text-center py-12 text-[#6F6F6F]">Loading...</td>
              </tr>
            ) : users.length === 0 ? (
              <tr>
                <td colSpan={6} className="text-center py-12 text-[#6F6F6F]">No users found</td>
              </tr>
            ) : (
              users.map((user, i) => (
                <motion.tr
                  key={user.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.02 }}
                  className="border-b border-white/[0.03] hover:bg-white/[0.02] transition-colors"
                >
                  <td className="py-3 px-3">
                    <div>
                      <p className="text-[#EAEAEA] font-medium">{user.displayName}</p>
                      <p className="text-xs text-[#6F6F6F]">{user.email}</p>
                    </div>
                  </td>
                  <td className="py-3 px-3">
                    <span className={`text-[11px] px-2 py-0.5 rounded-full font-medium ${ROLE_BADGES[user.role] || ''}`}>
                      {user.role}
                    </span>
                  </td>
                  <td className="py-3 px-3">
                    <span className={`text-[11px] px-2 py-0.5 rounded-full font-medium ${STATUS_BADGES[user.status] || ''}`}>
                      {user.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-[#8F8F8F]">{user.followerCount}</td>
                  <td className="py-3 px-3 text-[#8F8F8F] text-xs">{new Date(user.createdAt).toLocaleDateString()}</td>
                  <td className="py-3 px-3 text-right">
                    <div className="flex items-center justify-end gap-1">
                      <button
                        onClick={() => handleStatusChange(user.id, user.status === 'banned' ? 'active' : 'banned')}
                        className="p-1.5 rounded-lg hover:bg-white/5 transition-colors"
                        title={user.status === 'banned' ? 'Unban' : 'Ban'}
                      >
                        <Ban className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-red-400" />
                      </button>
                      <button className="p-1.5 rounded-lg hover:bg-white/5 transition-colors" title="Admin actions">
                        <Shield className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-purple-400" />
                      </button>
                      <button
                        onClick={() => handleDelete(user.id)}
                        className="p-1.5 rounded-lg hover:bg-white/5 transition-colors"
                        title="Delete"
                      >
                        <Trash2 className="w-3.5 h-3.5 text-[#6F6F6F] hover:text-red-400" />
                      </button>
                    </div>
                  </td>
                </motion.tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-3">
          <button
            onClick={() => setPage(p => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="p-2 rounded-lg bg-white/5 hover:bg-white/10 transition-colors disabled:opacity-30"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-sm text-[#8F8F8F]">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage(p => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="p-2 rounded-lg bg-white/5 hover:bg-white/10 transition-colors disabled:opacity-30"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  )
}
