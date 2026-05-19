export interface QueryOptimization {
  field: string
  index: string
  type: 'btree' | 'hash' | 'gin' | 'gist'
  cardinality: 'low' | 'medium' | 'high'
  query_pattern: string
}

export interface PaginationParams {
  page: number
  page_size: number
  cursor?: string
}

export interface CursorPage<T> {
  data: T[]
  next_cursor?: string
  has_more: boolean
  total: number
}

export function buildCursorPagination(params: PaginationParams): string {
  const offset = (params.page - 1) * params.page_size
  if (params.cursor) {
    return `&cursor=${encodeURIComponent(params.cursor)}&page_size=${params.page_size}`
  }
  return `&offset=${offset}&limit=${params.page_size}`
}

export function parseCursorResponse<T>(response: { data: T[]; next?: string; total: number }): CursorPage<T> {
  return {
    data: response.data,
    next_cursor: response.next,
    has_more: !!response.next,
    total: response.total,
  }
}

export function paginateArray<T>(arr: T[], page: number, pageSize: number): { data: T[]; total: number; pages: number } {
  const start = (page - 1) * pageSize
  return {
    data: arr.slice(start, start + pageSize),
    total: arr.length,
    pages: Math.ceil(arr.length / pageSize),
  }
}

export async function batchFetch<T>(
  ids: string[],
  fetchFn: (id: string) => Promise<T>,
  batchSize = 10
): Promise<Map<string, T>> {
  const results = new Map<string, T>()
  for (let i = 0; i < ids.length; i += batchSize) {
    const batch = ids.slice(i, i + batchSize)
    const promises = batch.map((id) =>
      fetchFn(id).then((result) => ({ id, result })).catch(() => null)
    )
    const settled = await Promise.all(promises)
    settled.forEach((item) => {
      if (item) results.set(item.id, item.result)
    })
  }
  return results
}

export const RECOMMENDED_INDEXES: QueryOptimization[] = [
  { field: 'created_at', index: 'idx_created_at', type: 'btree', cardinality: 'high', query_pattern: 'ORDER BY created_at DESC' },
  { field: 'category + created_at', index: 'idx_category_created', type: 'btree', cardinality: 'medium', query_pattern: 'WHERE category = ? ORDER BY created_at' },
  { field: 'user_id + created_at', index: 'idx_user_created', type: 'btree', cardinality: 'high', query_pattern: 'WHERE user_id = ? ORDER BY created_at' },
  { field: 'status + type', index: 'idx_status_type', type: 'btree', cardinality: 'low', query_pattern: 'WHERE status = ? AND type = ?' },
  { field: 'tags (array)', index: 'idx_tags', type: 'gin', cardinality: 'medium', query_pattern: 'WHERE tags @> array[?]' },
  { field: 'search_vector', index: 'idx_search', type: 'gin', cardinality: 'high', query_pattern: 'WHERE search_vector @@ to_tsquery(?)' },
  { field: 'company_id', index: 'idx_company_id', type: 'btree', cardinality: 'medium', query_pattern: 'WHERE company_id = ?' },
  { field: 'model_id', index: 'idx_model_id', type: 'btree', cardinality: 'medium', query_pattern: 'WHERE model_id = ?' },
]
