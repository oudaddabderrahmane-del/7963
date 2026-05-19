import apiClient from './client'
import type { VehicleModel } from './vehicles'

export interface AIRecommendation {
  model: VehicleModel
  score: number
  reasons: string[]
}

export interface CompareResult {
  better: VehicleModel
  worse: VehicleModel
  totalScore: { [id: string]: number }
  categoryWins: { [id: string]: string[] }
}

export async function getVehicleRecommendations(
  vehicleId: string,
  limit = 5
): Promise<{ data: AIRecommendation[] }> {
  const { data } = await apiClient.get('/api/v1/recommendations/vehicles', {
    params: { vehicle_id: vehicleId, limit },
  })
  return data
}

export async function getTrackRankings(params?: {
  page?: number
  track_type?: string
  country?: string
}): Promise<{
  data: { rank: number; model: VehicleModel; score: number; top_speed?: number; lap_time?: string }[]
  total: number
}> {
  const { data } = await apiClient.get('/api/v1/database/tracks/rankings', { params })
  return data
}

function normalize(v: number, max: number): number {
  return max > 0 ? Math.min(v / max, 1) : 0
}

export function computeVehicleScore(model: VehicleModel): number {
  const hp = model.horsepower || 0
  const torque = model.torque_nm || 0
  const speed = model.top_speed_kmh || 0
  const accel = model.zero_to_hundred ? Math.max(0, 20 - model.zero_to_hundred) : 0
  const aero = model.aero_score || 0
  const track = model.track_score || 0
  const reliability = model.reliability_score || 0
  const safety = model.safety_score || 0

  return (
    normalize(hp, 2000) * 0.25 +
    normalize(torque, 2000) * 0.15 +
    normalize(speed, 500) * 0.15 +
    normalize(accel, 20) * 0.15 +
    normalize(aero, 10) * 0.1 +
    normalize(track, 10) * 0.1 +
    normalize(reliability, 10) * 0.05 +
    normalize(safety, 10) * 0.05
  )
}

export function compareTwoVehicles(a: VehicleModel, b: VehicleModel): CompareResult {
  const categories: Record<string, (m: VehicleModel) => number> = {
    'Horsepower': (m) => m.horsepower || 0,
    'Torque': (m) => m.torque_nm || 0,
    'Top Speed': (m) => m.top_speed_kmh || 0,
    'Acceleration': (m) => m.zero_to_hundred ? 100 - m.zero_to_hundred : 0,
    'Aero': (m) => m.aero_score || 0,
    'Track': (m) => m.track_score || 0,
    'Reliability': (m) => m.reliability_score || 0,
    'Weight': (m) => m.weight_kg ? 10000 - m.weight_kg : 0,
  }

  const aWins: string[] = []
  const bWins: string[] = []

  Object.entries(categories).forEach(([name, fn]) => {
    const va = fn(a)
    const vb = fn(b)
    if (va > vb) aWins.push(name)
    else if (vb > va) bWins.push(name)
  })

  const scoreA = computeVehicleScore(a)
  const scoreB = computeVehicleScore(b)

  return {
    better: scoreA >= scoreB ? a : b,
    worse: scoreA < scoreB ? a : b,
    totalScore: { [a.id]: Math.round(scoreA * 100), [b.id]: Math.round(scoreB * 100) },
    categoryWins: { [a.id]: aWins, [b.id]: bWins },
  }
}

export function findSimilarVehicles(
  target: VehicleModel,
  candidates: VehicleModel[],
  limit = 4
): AIRecommendation[] {
  const targetScore = computeVehicleScore(target)

  const scored = candidates
    .filter((c) => c.id !== target.id)
    .map((c) => {
      const score = computeVehicleScore(c)
      const diff = Math.abs(score - targetScore)
      const relevance = Math.max(0, 1 - diff)

      const reasons: string[] = []
      const sameCategory = target.category && c.category === target.category
      const sameBody = target.body_type && c.body_type === target.body_type
      const hpDiff = target.horsepower && c.horsepower
        ? Math.abs(target.horsepower - c.horsepower)
        : Infinity
      const perfClose = hpDiff < 100

      if (sameCategory) reasons.push(`Same category: ${c.category}`)
      if (sameBody) reasons.push(`Same body type: ${c.body_type}`)
      if (perfClose) reasons.push(`Similar power output`)
      if (c.horsepower && target.horsepower && c.horsepower > target.horsepower) {
        reasons.push(`+${c.horsepower - target.horsepower} HP more`)
      }
      if (reasons.length === 0) reasons.push('Comparable performance')

      return { model: c, score: Math.round(relevance * 100), reasons }
    })
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)

  return scored
}
