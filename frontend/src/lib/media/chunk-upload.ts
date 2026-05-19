export interface ChunkUploadOptions {
  file: File
  url: string
  chunkSize?: number
  onProgress?: (percent: number) => void
  onChunkComplete?: (chunkIndex: number, totalChunks: number) => void
  signal?: AbortSignal
  headers?: Record<string, string>
}

export interface ChunkUploadResult {
  uploadId: string
  success: boolean
  error?: string
}

const CHUNK_SIZE = 5 * 1024 * 1024

function getUploadId(file: File): string {
  const stored = localStorage.getItem(`chunk_${file.name}_${file.size}`)
  if (stored) return stored
  const id = `upload_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`
  localStorage.setItem(`chunk_${file.name}_${file.size}`, id)
  return id
}

function getCompletedChunks(uploadId: string): number[] {
  try {
    const data = localStorage.getItem(`chunks_${uploadId}`)
    return data ? JSON.parse(data) : []
  } catch { return [] }
}

function markChunkComplete(uploadId: string, index: number) {
  const completed = getCompletedChunks(uploadId)
  if (!completed.includes(index)) {
    completed.push(index)
    localStorage.setItem(`chunks_${uploadId}`, JSON.stringify(completed))
  }
}

function clearUploadState(uploadId: string) {
  const keys = Object.keys(localStorage)
  keys.forEach(k => {
    if (k.startsWith(`chunks_${uploadId}`) || k.startsWith(`chunk_`)) {
      localStorage.removeItem(k)
    }
  })
}

export async function uploadInChunks({
  file,
  url,
  chunkSize = CHUNK_SIZE,
  onProgress,
  onChunkComplete,
  signal,
  headers,
}: ChunkUploadOptions): Promise<ChunkUploadResult> {
  const totalChunks = Math.ceil(file.size / chunkSize)
  const uploadId = getUploadId(file)
  const completedChunks = getCompletedChunks(uploadId)
  let aborted = false

  if (signal) {
    signal.addEventListener('abort', () => { aborted = true }, { once: true })
  }

  for (let i = 0; i < totalChunks; i++) {
    if (aborted) return { uploadId, success: false, error: 'Upload cancelled' }
    if (completedChunks.includes(i)) {
      onProgress?.(Math.round(((i + 1) / totalChunks) * 100))
      continue
    }

    const start = i * chunkSize
    const end = Math.min(start + chunkSize, file.size)
    const chunk = file.slice(start, end)

    const formData = new FormData()
    formData.append('file', chunk, file.name)
    formData.append('upload_id', uploadId)
    formData.append('chunk_index', String(i))
    formData.append('total_chunks', String(totalChunks))
    formData.append('original_name', file.name)
    formData.append('file_size', String(file.size))
    formData.append('file_type', file.type)

    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { ...headers },
        body: formData,
        signal,
      })

      if (!res.ok) {
        const errText = await res.text().catch(() => 'Upload failed')
        return { uploadId, success: false, error: `Chunk ${i + 1}/${totalChunks}: ${errText}` }
      }

      markChunkComplete(uploadId, i)
      const percent = Math.round(((i + 1) / totalChunks) * 100)
      onProgress?.(percent)
      onChunkComplete?.(i, totalChunks)
    } catch (err: any) {
      if (err.name === 'AbortError') {
        return { uploadId, success: false, error: 'Upload cancelled' }
      }
      return { uploadId, success: false, error: `Chunk ${i + 1}/${totalChunks}: ${err.message || 'Network error'}` }
    }
  }

  clearUploadState(uploadId)
  return { uploadId, success: true }
}

export function getUploadProgress(uploadId: string, totalChunks: number): number {
  const completed = getCompletedChunks(uploadId)
  return Math.round((completed.length / totalChunks) * 100)
}

export function cancelUpload(file: File) {
  const uploadId = getUploadId(file)
  clearUploadState(uploadId)
}
