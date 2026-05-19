import apiClient from './client'

export interface WalletBalance {
  balance: number
  pending: number
  lifetime_earnings: number
  currency: string
}

export interface Transaction {
  id: string
  type: 'tip' | 'subscription' | 'super_chat' | 'withdrawal' | 'gift' | 'payout'
  amount: number
  status: 'completed' | 'pending' | 'failed'
  description: string
  created_at: string
}

export interface WithdrawalRequest {
  amount: number
  method: 'stripe' | 'paypal' | 'bank' | 'crypto'
  account_details: string
}

export interface PayoutMethod {
  id: string
  type: 'stripe' | 'paypal' | 'bank' | 'crypto'
  label: string
  is_default: boolean
  details: string
}

export async function getWalletBalance(): Promise<WalletBalance> {
  const { data } = await apiClient.get('/api/v1/wallet/balance')
  return data.data
}

export async function getTransactions(page = 1): Promise<{ data: Transaction[]; total: number }> {
  const { data } = await apiClient.get('/api/v1/wallet/transactions', { params: { page, page_size: 20 } })
  return data
}

export async function getPayoutMethods(): Promise<PayoutMethod[]> {
  const { data } = await apiClient.get('/api/v1/wallet/payout-methods')
  return data.data
}

export async function requestWithdrawal(req: WithdrawalRequest): Promise<void> {
  await apiClient.post('/api/v1/wallet/withdraw', req)
}

export async function getEarningsOverview(period: '7d' | '30d' | '90d' | '1y' = '30d'): Promise<{
  total: number
  breakdown: { tips: number; subscriptions: number; super_chat: number; gifts: number }
  daily: { date: string; amount: number }[]
}> {
  const { data } = await apiClient.get('/api/v1/wallet/earnings', { params: { period } })
  return data.data
}
