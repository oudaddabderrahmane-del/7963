'use client'

import { useState } from 'react'

const PROJECTS = [
  { id: '1', title: 'Hyperion GT - Aero Package', status: 'In Development', team: 'Aero Division', progress: 72, due: 'Q3 2025', priority: 'high', members: 6, description: 'Active aerodynamics with DRS and adaptive wing profiles for the Hyperion GT hypercar.' },
  { id: '2', title: 'Electric Powertrain V2', status: 'Testing', team: 'Powertrain', progress: 45, due: 'Q1 2026', priority: 'high', members: 12, description: 'Next-gen 1,200kW dual motor electric drivetrain with torque vectoring.' },
  { id: '3', title: 'Telemetry AI Pipeline', status: 'Deployed', team: 'AI/ML', progress: 95, due: 'Q2 2025', priority: 'medium', members: 4, description: 'Real-time telemetry analysis and driver scoring ML pipeline.' },
  { id: '4', title: 'Chassis Weight Reduction', status: 'Research', team: 'Chassis', progress: 15, due: 'Q4 2025', priority: 'medium', members: 5, description: 'Monocoque weight optimization using generative design and new composites.' },
  { id: '5', title: 'Sim Racing Platform Sync', status: 'In Development', team: 'Software', progress: 60, due: 'Q3 2025', priority: 'low', members: 3, description: 'Integration layer for sim racing telemetry import and comparison.' },
  { id: '6', title: 'Battery Thermal Management', status: 'Testing', team: 'Powertrain', progress: 38, due: 'Q2 2026', priority: 'high', members: 8, description: 'Advanced liquid cooling with predictive thermal load management.' },
]

const CAD_FILES = [
  { name: 'Hyperion_Chassis_v4.step', size: '245 MB', version: '4.2', updated: '2h ago' },
  { name: 'Aero_Wing_Assembly.step', size: '89 MB', version: '2.1', updated: '1d ago' },
  { name: 'Battery_Pack_BOM.xlsx', size: '12 MB', version: '1.0', updated: '3d ago' },
  { name: 'Suspension_Geometry.FCStd', size: '156 MB', version: '3.0', updated: '5d ago' },
]

export default function EngineeringPage() {
  const [tab, setTab] = useState<'projects' | 'cad' | 'simulations' | 'discussions'>('projects')

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="fixed inset-0 bg-gradient-radial from-transparent via-black/80 to-black pointer-events-none" />

      <div className="page-container relative">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="section-title text-white">
              <span className="text-white">Engineering</span> Hub
            </h1>
            <p className="section-subtitle">Design, simulate, build — the future of motion engineering</p>
          </div>
          <button className="btn-primary !px-5 !py-2.5 !text-xs">New Project</button>
        </div>

        <div className="flex gap-3 mb-8 overflow-x-auto">
          {[
            { id: 'projects', label: 'Projects', count: PROJECTS.length },
            { id: 'cad', label: 'CAD Library', count: CAD_FILES.length },
            { id: 'simulations', label: 'Simulations', count: 8 },
            { id: 'discussions', label: 'Discussions', count: 24 },
          ].map((t) => (
            <button key={t.id} onClick={() => setTab(t.id as typeof tab)}
              className={`px-5 py-2.5 rounded-lg text-xs font-semibold uppercase tracking-wider whitespace-nowrap transition-all flex items-center gap-2 ${
                tab === t.id ? 'bg-white/[0.06] text-white border border-white/20'
                : 'bg-white/5 text-white/30 border border-white/10'
              }`}>
              {t.label}
              <span className="text-[10px] text-white/20">({t.count})</span>
            </button>
          ))}
        </div>

        {tab === 'projects' && (
          <>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {PROJECTS.map((p, i) => (
                <div key={p.id} className="glass-card animate-fade-in" style={{ animationDelay: `${i * 0.08}s` }}>
                  <div className="flex items-start justify-between mb-3">
                    <span className={`text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded ${
                      p.priority === 'high' ? 'bg-white/[0.06] text-white' :
                      p.priority === 'medium' ? 'bg-white/[0.06] text-white/60' :
                      'bg-white/[0.06] text-white'
                    }`}>{p.priority} priority</span>
                    <span className="text-[10px] text-white/30">{p.status}</span>
                  </div>
                  <h3 className="text-white font-semibold mb-1">{p.title}</h3>
                  <p className="text-xs text-white/40 mb-3">{p.team} · {p.due}</p>
                  <p className="text-xs text-white/50 leading-relaxed mb-4 line-clamp-2">{p.description}</p>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs text-white/30">{p.members} members</span>
                    <span className="text-xs font-mono text-white">{p.progress}%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-bar-fill" style={{ width: `${p.progress}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {tab === 'cad' && (
          <div className="glass-card">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">CAD Library</h3>
            <div className="space-y-2">
              {CAD_FILES.map((f, i) => (
                <div key={i} className="flex items-center gap-4 p-4 rounded-lg bg-white/[0.02] hover:bg-white/[0.05] transition-colors">
                  <div className="w-10 h-10 rounded-lg bg-white/[0.06] flex items-center justify-center">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="1.5">
                      <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/>
                    </svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-white font-medium truncate">{f.name}</p>
                    <p className="text-xs text-white/30">v{f.version} · {f.size} · Updated {f.updated}</p>
                  </div>
                  <button className="btn-ghost !py-1.5 !px-3 !text-[10px]">Download</button>
                </div>
              ))}
            </div>
            <div className="mt-4 pt-4 border-t border-white/[0.06]">
              <button className="btn-ghost w-full !py-2 !text-xs">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="inline mr-2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
                Upload CAD File
              </button>
            </div>
          </div>
        )}

        {tab === 'simulations' && (
          <div className="grid md:grid-cols-2 gap-6">
            {[
              { name: 'CFD - Hyperion GT', status: 'Running', progress: 67, type: 'CFD Analysis', cells: '24M' },
              { name: 'Crash Simulation', status: 'Queued', progress: 0, type: 'FEA', elements: '8M' },
              { name: 'Thermal Analysis', status: 'Completed', progress: 100, type: 'Thermal', nodes: '12M' },
              { name: 'Aero Acoustic', status: 'Running', progress: 34, type: 'CFD', cells: '18M' },
            ].map((sim, i) => (
              <div key={i} className="glass-card">
                <div className="flex items-center justify-between mb-3">
                  <span className="badge text-[10px]">{sim.type}</span>
                  <span className={`text-[10px] font-semibold ${
                    sim.status === 'Running' ? 'text-white' :
                    sim.status === 'Completed' ? 'text-white/60' :
                    'text-white/60'
                  }`}>{sim.status}</span>
                </div>
                <h3 className="text-white font-semibold mb-2">{sim.name}</h3>
                <p className="text-xs text-white/30 mb-3">{sim.cells || sim.elements || sim.nodes} elements</p>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs text-white/30">Progress</span>
                  <span className="text-xs font-mono text-white">{sim.progress}%</span>
                </div>
                <div className="progress-bar">
                  <div className="progress-bar-fill" style={{ width: `${sim.progress}%` }} />
                </div>
              </div>
            ))}
          </div>
        )}

        {tab === 'discussions' && (
          <div className="glass-card">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">Technical Discussions</h3>
            <div className="space-y-3">
              {[
                { title: 'Optimal gearbox ratios for Hyperion GT', author: 'Marco V.', replies: 23, activity: '2h ago', pinned: true },
                { title: 'Battery cooling channel design feedback', author: 'Sarah K.', replies: 15, activity: '5h ago', pinned: false },
                { title: 'CFD mesh quality standards - proposal', author: 'Dr. Wei', replies: 31, activity: '1d ago', pinned: true },
                { title: 'Torque vectoring algorithm discussion', author: 'Alex R.', replies: 8, activity: '2d ago', pinned: false },
                { title: 'Integration test results - v4.2', author: 'Maria L.', replies: 12, activity: '3d ago', pinned: false },
              ].map((d, i) => (
                <div key={i} className="flex items-start gap-4 p-3 rounded-lg bg-white/[0.02] hover:bg-white/[0.05] transition-colors cursor-pointer">
                  {d.pinned && (
                    <svg className="w-4 h-4 mt-0.5 shrink-0 text-white/40" viewBox="0 0 24 24" fill="currentColor"><path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6h1.6v-6H18v-2l-2-2z"/></svg>
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-white font-medium">{d.title}</p>
                    <p className="text-xs text-white/30 mt-0.5">{d.author} · {d.replies} replies · {d.activity}</p>
                  </div>
                  <svg className="w-4 h-4 text-white/20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 18l6-6-6-6"/></svg>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
