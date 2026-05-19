'use client'

export default function ProfilePage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Rider Profile</h1>

      <div className="glass-card !p-6">
        <div className="flex items-start gap-6">
          <div className="w-24 h-24 rounded-2xl bg-white/10 flex items-center justify-center text-3xl border border-white/10 shrink-0">◈</div>
          <div className="flex-1">
            <div className="flex items-center gap-3">
              <h2 className="text-2xl font-bold text-white">Your Name</h2>
              <span className="px-3 py-1 rounded-full text-[10px] font-bold uppercase bg-white/10 text-white border border-white/20">Gold Rider</span>
            </div>
            <p className="text-sm text-white/40 mt-1">Professional GT / Sim Racing Athlete</p>
            <div className="flex items-center gap-4 mt-3 text-xs text-white/30">
              <span>🇲🇦 Morocco</span>
              <span>🏁 8 Years Experience</span>
              <span>🏆 12 Championships</span>
            </div>
          </div>
          <button className="btn-primary !px-6 !py-2.5 !text-xs">Save Changes</button>
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Edit Profile</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Display Name</label>
              <input className="input-futuristic" defaultValue="Your Name" />
            </div>
            <div>
              <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Bio</label>
              <textarea className="input-futuristic min-h-[80px] resize-none" defaultValue="Professional motorsport athlete with a passion for GT racing, sim racing, and automotive engineering." />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Country</label>
                <input className="input-futuristic" defaultValue="Morocco" />
              </div>
              <div>
                <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Categories</label>
                <input className="input-futuristic" defaultValue="GT, Sim Racing, Drift" />
              </div>
            </div>
            <div>
              <label className="block text-xs uppercase tracking-widest text-white/35 mb-2">Social Links</label>
              <input className="input-futuristic" placeholder="Instagram URL" />
              <input className="input-futuristic mt-2" placeholder="YouTube URL" />
              <input className="input-futuristic mt-2" placeholder="Twitch URL" />
            </div>
          </div>
        </div>

        <div className="glass-card !p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Rider CV</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 rounded bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-xs font-medium text-white">2025 GT World Championship</div>
                <div className="text-[10px] text-white/30">Winner · 12 races · 8 podiums</div>
              </div>
              <span className="text-xs text-white/50">🏆</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-xs font-medium text-white">2024 Sim Racing Pro Series</div>
                <div className="text-[10px] text-white/30">2nd Place · 24H of Le Mans Virtual</div>
              </div>
              <span className="text-xs text-white/50">🥈</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded bg-white/[0.03] border border-white/5">
              <div>
                <div className="text-xs font-medium text-white">2024 Drift Masters</div>
                <div className="text-[10px] text-white/30">3rd Place · European Championship</div>
              </div>
              <span className="text-xs text-white/50">🥉</span>
            </div>
            <button className="btn-ghost w-full !text-xs mt-2">+ Add Achievement</button>
          </div>

          <h3 className="text-sm font-semibold text-white mt-6 mb-3">Export CV</h3>
          <div className="flex gap-3">
            <button className="btn-primary !px-4 !py-2 !text-xs">Download PDF</button>
            <button className="btn-ghost !px-4 !py-2 !text-xs">Share Public Link</button>
          </div>
        </div>
      </div>
    </div>
  )
}
