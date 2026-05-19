import apiClient from './client'

export interface Plan {
  price: number
  interval: string
  features: string[]
}

export interface Subscription {
  id: string
  plan_type: string
  status: string
  amount: number
  interval: string
  current_period_end?: string
}

export interface Campaign {
  id: string
  title: string
  ad_type: string
  is_active: boolean
  budget_total: number
  spend_total: number
  impressions: number
  clicks: number
  ctr: number
}

export async function getPlans(): Promise<Record<string, Plan>> {
  const { data } = await apiClient.get('/api/v1/monetization/plans')
  return data.data
}

export async function createSubscription(
  planType: string
): Promise<Subscription> {
  const { data } = await apiClient.post('/api/v1/monetization/subscriptions', {
    plan_type: planType,
  })
  return data.data
}

export async function getSubscription(): Promise<Subscription | null> {
  const { data } = await apiClient.get('/api/v1/monetization/subscriptions')
  return data.data
}

export async function cancelSubscription(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/monetization/subscriptions/${id}`)
}

export async function createCampaign(campaign: {
  title: string
  ad_type: string
  budget_total: number
  target_url?: string
}): Promise<{ id: string }> {
  const { data } = await apiClient.post('/api/v1/monetization/campaigns', campaign)
  return data.data
}

export async function getCampaignAnalytics(
  campaignId: string
): Promise<Campaign> {
  const { data } = await apiClient.get(
    `/api/v1/monetization/campaigns/${campaignId}`
  )
  return data.data
}

export async function createBoost(
  contentId: string,
  contentType: string,
  amount: number
): Promise<{ id: string; amount: number }> {
  const { data } = await apiClient.post('/api/v1/monetization/boosts', {
    content_id: contentId,
    content_type: contentType,
    amount,
  })
  return data.data
}

export async function createPaymentIntent(
  amount: number,
  currency = 'usd',
  description?: string
): Promise<{ client_secret: string; payment_intent_id: string }> {
  const { data } = await apiClient.post(
    '/api/v1/monetization/payments/create-intent',
    { amount, currency, description }
  )
  return data.data
}
