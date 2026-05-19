'use client'

const videos = [
  { title: 'Nürburgring Hot Lap - BMW M4', views: '234K', duration: '14:22', date: '3 days ago', status: 'published' },
  { title: 'Building the Ultimate Track Car', views: '89K', duration: '22:15', date: '1 week ago', status: 'published' },
  { title: 'Interview with Pro GT Driver', views: '156K', duration: '18:40', date: '2 weeks ago', status: 'published' },
]

export default function VideosPage() {
  return (
    <div className="space-y-8 max-w-5xl">
      <h1 className="text-3xl font-black text-white tracking-tight">Video Studio</h1>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Upload Video</h3>
        <div className="border-2 border-dashed border-white/10 rounded-xl p-12 text-center hover:border-white/30 transition-colors cursor-pointer">
          <svg className="w-10 h-10 mx-auto mb-3 text-white/30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 4v16M17 4v16M3 8h4m10 0h4M3 12h18M3 16h4m10 0h4M4 20h16a1 1 0 001-1V5a1 1 0 00-1-1H4a1 1 0 00-1 1v14a1 1 0 001 1z"/></svg>
          <p className="text-sm text-white/40">Drop video files here</p>
          <p className="text-xs text-white/20 mt-1">MP4, MOV, AVI · Up to 2GB</p>
        </div>
        <div className="mt-4 space-y-3">
          <input className="input-futuristic" placeholder="Video title" />
          <textarea className="input-futuristic min-h-[80px] resize-none" placeholder="Description" />
          <div className="flex items-center gap-3">
            <button className="btn-primary !px-6 !py-2.5 !text-xs">Upload</button>
            <button className="btn-ghost !px-6 !py-2.5 !text-xs">Set Thumbnail</button>
          </div>
        </div>
      </div>
      <div className="glass-card !p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Your Videos</h3>
        <div className="space-y-2">
          {videos.map((v) => (
            <div key={v.title} className="flex items-center gap-4 p-3 rounded-lg bg-white/[0.03] border border-white/5">
              <div className="w-32 h-18 bg-white/[0.05] rounded-lg flex items-center justify-center text-white/20 text-[10px] shrink-0">THUMBNAIL</div>
              <div className="min-w-0 flex-1">
                <div className="text-sm text-white font-medium">{v.title}</div>
                <div className="flex items-center gap-3 text-[10px] text-white/30 mt-1">
                  <span>{v.views} views</span>
                  <span>{v.duration}</span>
                  <span>{v.date}</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded text-[10px] font-semibold uppercase bg-white/15 text-white">{v.status}</span>
                <button className="text-white/30 hover:text-white text-xs">Edit</button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
