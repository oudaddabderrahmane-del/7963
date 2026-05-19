import { create } from 'zustand'
import {
  WalletBalance,
  Transaction,
  PayoutMethod,
  getWalletBalance,
  getTransactions,
  getPayoutMethods,
  requestWithdrawal,
  getEarningsOverview,
  WithdrawalRequest,
} from '@/lib/api/wallet'

interface EarningsBreakdown {
  tips: number
  subscriptions: number
  super_chat: number
  gifts: number
}

interface DailyEarning {
  date: string
  amount: number
}

interface WalletState {
  balance: WalletBalance | null
  transactions: Transaction[]
  payoutMethods: PayoutMethod[]
  totalTransactions: number
  earningsBreakdown: EarningsBreakdown | null
  dailyEarnings: DailyEarning[]
  isLoading: boolean
  isWithdrawing: boolean

  fetchBalance: () => Promise<void>
  fetchTransactions: (page?: number) => Promise<void>
  fetchPayoutMethods: () => Promise<void>
  fetchEarnings: (period?: '7d' | '30d' | '90d' | '1y') => Promise<void>
  withdraw: (req: WithdrawalRequest) => Promise<boolean>
}

export const useWalletStore = create<WalletState>((set) => ({
  balance: null,
  transactions: [],
  payoutMethods: [],
  totalTransactions: 0,
  earningsBreakdown: null,
  dailyEarnings: [],
  isLoading: false,
  isWithdrawing: false,

  fetchBalance: async () => {
    try {
      const balance = await getWalletBalance()
      set({ balance })
    } catch { /* silent */ }
  },

  fetchTransactions: async (page = 1) => {
    set({ isLoading: true })
    try {
      const res = await getTransactions(page)
      set({ transactions: res.data, totalTransactions: res.total, isLoading: false })
    } catch { set({ isLoading: false }) }
  },

  fetchPayoutMethods: async () => {
    try {
      const methods = await getPayoutMethods()
      set({ payoutMethods: methods })
    } catch { /* silent */ }
  },

  fetchEarnings: async (period = '30d') => {
    try {
      const res = await getEarningsOverview(period)
      set({ earningsBreakdown: res.breakdown, dailyEarnings: res.daily })
    } catch { /* silent */ }
  },

  withdraw: async (req) => {
    set({ isWithdrawing: true })
    try {
      await requestWithdrawal(req)
      await getWalletBalance().then((balance) => set({ balance }))
      set({ isWithdrawing: false })
      return true
    } catch {
      set({ isWithdrawing: false })
      return false
    }
  },
}))
