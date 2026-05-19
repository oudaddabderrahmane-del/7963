'use client'

import { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, FileText, Check, X, AlertTriangle, Download, ChevronDown } from 'lucide-react'

interface ImportRow {
  row: number
  model_name: string
  company: string
  errors: string[]
  valid: boolean
}

const REQUIRED_FIELDS = ['model_name', 'company']
const EXPECTED_HEADERS = [
  'model_name', 'company', 'category', 'year_start', 'year_end',
  'horsepower', 'torque_nm', 'top_speed_kmh', 'zero_to_hundred',
  'weight_kg', 'engine_type', 'engine_cc', 'cylinders',
  'transmission', 'drive_type', 'fuel_type', 'body_type',
  'trim', 'generation', 'battery_capacity',
]

export function BulkImportTool() {
  const [step, setStep] = useState<'upload' | 'preview' | 'importing' | 'done'>('upload')
  const [rows, setRows] = useState<ImportRow[]>([])
  const [progress, setProgress] = useState(0)
  const [summary, setSummary] = useState({ imported: 0, skipped: 0, errors: 0 })
  const fileInputRef = useRef<HTMLInputElement>(null)

  const parseCSV = (text: string): ImportRow[] => {
    const lines = text.split('\n').filter(l => l.trim())
    if (lines.length < 2) return []

    const headers = lines[0].split(',').map(h => h.trim().toLowerCase())
    return lines.slice(1).map((line, i) => {
      const values = line.split(',').map(v => v.trim())
      const row: Record<string, string> = {}
      headers.forEach((h, j) => { row[h] = values[j] || '' })
      const errors: string[] = []
      REQUIRED_FIELDS.forEach(f => { if (!row[f]) errors.push(`Missing ${f}`) })
      if (row.horsepower && isNaN(Number(row.horsepower))) errors.push('Invalid horsepower')
      return { row: i + 2, model_name: row.model_name || '', company: row.company || '', errors, valid: errors.length === 0 }
    })
  }

  const handleFile = (file: File) => {
    if (!file.name.endsWith('.csv')) return alert('Please upload a CSV file')
    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target?.result as string
      const parsed = parseCSV(text)
      if (parsed.length === 0) return alert('No valid rows found')
      setRows(parsed)
      setStep('preview')
    }
    reader.readAsText(file)
  }

  const downloadTemplate = () => {
    const csv = [EXPECTED_HEADERS.join(','), EXPECTED_HEADERS.map(() => '').join(',')].join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '7963-vehicle-import-template.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  const startImport = () => {
    setStep('importing')
    const valid = rows.filter(r => r.valid)
    let imported = 0, skipped = 0, errors = 0
    const interval = setInterval(() => {
      if (imported + skipped + errors >= valid.length) {
        clearInterval(interval)
        setSummary({ imported, skipped, errors })
        setStep('done')
        return
      }
      const batch = Math.min(5, valid.length - imported - skipped - errors)
      imported += batch
      setProgress(Math.round(((imported + skipped + errors) / valid.length) * 100))
    }, 200)
  }

  const validCount = rows.filter(r => r.valid).length
  const errorCount = rows.filter(r => !r.valid).length

  return (
    <div className="max-w-3xl mx-auto">
      <AnimatePresence mode="wait">
        {step === 'upload' && (
          <motion.div key="upload" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="text-center space-y-6">
            <div className="mx-auto w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center">
              <Upload className="w-8 h-8 text-[#EAEAEA]" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-[#EAEAEA]">Bulk Import Vehicles</h3>
              <p className="text-sm text-[#8F8F8F] mt-1">Upload a CSV file with vehicle data</p>
            </div>
            <div
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed border-white/10 rounded-2xl p-10 cursor-pointer hover:border-white/20 transition-colors"
            >
              <Upload className="w-10 h-10 text-[#6F6F6F] mx-auto mb-3" />
              <p className="text-sm text-[#8F8F8F]">Click to upload or drag & drop</p>
              <p className="text-xs text-[#6F6F6F] mt-1">CSV files only</p>
              <input ref={fileInputRef} type="file" accept=".csv" onChange={e => { if (e.target.files?.[0]) handleFile(e.target.files[0]) }} className="hidden" />
            </div>
            <button onClick={downloadTemplate} className="text-sm text-[#8F8F8F] hover:text-[#EAEAEA] transition-colors flex items-center gap-2 mx-auto">
              <Download className="w-4 h-4" /> Download CSV template
            </button>
          </motion.div>
        )}

        {step === 'preview' && (
          <motion.div key="preview" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-[#EAEAEA]">Preview</h3>
                <p className="text-xs text-[#8F8F8F]">{rows.length} rows · {validCount} valid · {errorCount} with errors</p>
              </div>
              <div className="flex gap-2">
                <button onClick={() => setStep('upload')} className="px-4 py-2 rounded-xl bg-white/5 text-[#8F8F8F] hover:text-[#EAEAEA] text-sm transition-colors">Cancel</button>
                {validCount > 0 && (
                  <button onClick={startImport} className="px-4 py-2 rounded-xl bg-white/10 text-[#EAEAEA] text-sm font-medium hover:bg-white/15 transition-colors">
                    Import {validCount} Vehicles
                  </button>
                )}
              </div>
            </div>
            <div className="max-h-96 overflow-y-auto space-y-1">
              {rows.map((r, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.01 }}
                  className={`flex items-center gap-3 p-3 rounded-lg text-sm ${
                    r.valid ? 'bg-white/[0.02]' : 'bg-red-500/[0.04]'
                  }`}
                >
                  <div className={`w-6 h-6 rounded-lg flex items-center justify-center flex-shrink-0 ${
                    r.valid ? 'bg-green-500/10' : 'bg-red-500/10'
                  }`}>
                    {r.valid ? <Check className="w-3.5 h-3.5 text-green-400" /> : <X className="w-3.5 h-3.5 text-red-400" />}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-[#EAEAEA] truncate font-medium">{r.model_name || '—'}</p>
                    <p className="text-xs text-[#6F6F6F]">Row {r.row} · {r.company || '—'}</p>
                  </div>
                  {r.errors.length > 0 && (
                    <div className="flex items-center gap-1">
                      <AlertTriangle className="w-3.5 h-3.5 text-yellow-400" />
                      <span className="text-xs text-yellow-400">{r.errors[0]}</span>
                    </div>
                  )}
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}

        {step === 'importing' && (
          <motion.div key="importing" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center space-y-6 py-12">
            <div className="w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center mx-auto">
              <Upload className="w-8 h-8 text-[#EAEAEA] animate-pulse" />
            </div>
            <h3 className="text-lg font-semibold text-[#EAEAEA]">Importing...</h3>
            <div className="max-w-sm mx-auto">
              <div className="h-2 rounded-full bg-white/5 overflow-hidden">
                <motion.div className="h-full bg-white/20 rounded-full" initial={{ width: 0 }} animate={{ width: `${progress}%` }} transition={{ duration: 0.3 }} />
              </div>
              <p className="text-xs text-[#8F8F8F] mt-2">{progress}% complete</p>
            </div>
          </motion.div>
        )}

        {step === 'done' && (
          <motion.div key="done" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="text-center space-y-6 py-8">
            <div className="mx-auto w-16 h-16 rounded-2xl bg-green-500/10 flex items-center justify-center">
              <Check className="w-8 h-8 text-green-400" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-[#EAEAEA]">Import Complete</h3>
              <div className="flex items-center justify-center gap-6 mt-4 text-sm">
                <div><p className="text-2xl font-semibold text-green-400">{summary.imported}</p><p className="text-[#8F8F8F] text-xs">Imported</p></div>
                <div><p className="text-2xl font-semibold text-yellow-400">{summary.skipped}</p><p className="text-[#8F8F8F] text-xs">Skipped</p></div>
                <div><p className="text-2xl font-semibold text-red-400">{summary.errors}</p><p className="text-[#8F8F8F] text-xs">Errors</p></div>
              </div>
            </div>
            <button onClick={() => { setStep('upload'); setRows([]); setProgress(0) }} className="px-6 py-2.5 rounded-xl bg-white/10 text-[#EAEAEA] font-medium hover:bg-white/15 transition-colors">
              Import More
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
