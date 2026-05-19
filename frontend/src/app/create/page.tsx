'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { usePathname } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { useAuth } from '@/contexts/AuthContext'
import { uploadVideo, startLiveStream, createPost, uploadShort, getMyContent, scheduleLiveStream, getCreatorAnalytics } from '@/lib/api/social'
import { uploadFile } from '@/lib/api/media'
import { Logo } from '@/components/ui/Logo'
import { contentOptimize, prepublishScore, optimizeTitle, generateThumbnails, getBestPostTime, generateHashtags, getCreatorHealth, checkDuplication, checkContentQuality, getDailyMissions, claimMissionReward, getCreatorLevel, getStreak, getGrowthCoachInsights, getCreatorGoals, getAchievements, suggestCommentReply, getCreatorHeatmap, checkRetention } from '@/lib/api/ai'
import { useDrafts, DragDropZone, LivePreview, Skeleton, AIAssistPanel, UploadProgress, RetryBar, PrePublishScore, SmartTitleOptimizer, AutoThumbnailAI, BestPostTimeDisplay, HashtagEngine, CreatorHealth, SmartDraftHistory, DuplicationWarning, QualityCheck, useDraftHistory, DailyMissions, CreatorLevel, StreakDisplay, GrowthCoach, GoalTracker, AchievementGrid, CommentReplyAI, CreatorHeatmap, RetentionBanner } from './_shared'

type ContentTab = 'posts' | 'videos' | 'shorts' | 'live'
type CreatorCard = 'post' | 'video' | 'short' | 'live' | null

const CATEGORIES = ['Racing', 'MotoGP', 'Drift', 'Engineering', 'Telemetry', 'Sim Racing', 'Cycling', 'Hypercar', 'Freestyle']

export default function CreatePage() {
  const { user } = useAuth()
  const pathname = usePathname()
  const { saveDraft, loadDraft, clearDraft } = useDrafts()
  const { getVersions: getDraftVersions, saveVersion: saveDraftVersion, restoreVersion: restoreDraftVersion, clearVersions: clearDraftVersions } = useDraftHistory()

  const [activeCard, setActiveCard] = useState<CreatorCard>(null)
  const [activeTab, setActiveTab] = useState<ContentTab>('posts')
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [successMsg, setSuccessMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const [liveKey, setLiveKey] = useState('')
  const [showDraftPrompt, setShowDraftPrompt] = useState(false)

  const [postForm, setPostForm] = useState({ title: '', description: '', category: '', tags: '' })
  const [videoForm, setVideoForm] = useState({ title: '', description: '', category: '', tags: '' })
  const [shortForm, setShortForm] = useState({ title: '', tags: '' })
  const [liveForm, setLiveForm] = useState({ title: '', description: '', category: '', privacy: 'public', scheduled_at: '', co_host: '', telemetry: false })
  const [liveThumbnail, setLiveThumbnail] = useState<File | null>(null)

  const videoFileRef = useRef<HTMLInputElement>(null)
  const videoThumbRef = useRef<HTMLInputElement>(null)
  const shortFileRef = useRef<HTMLInputElement>(null)
  const postImageRef = useRef<HTMLInputElement>(null)
  const [videoFile, setVideoFile] = useState<File | null>(null)
  const [shortFile, setShortFile] = useState<File | null>(null)
  const [postImage, setPostImage] = useState<File | null>(null)
  const [videoThumb, setVideoThumb] = useState<File | null>(null)

  const [videoQuality, setVideoQuality] = useState('Auto')
  const [liveQuality, setLiveQuality] = useState('Auto')
  const [liveLatency, setLiveLatency] = useState('normal')
  const [aiResult, setAiResult] = useState<any>(null)
  const [aiLoading, setAiLoading] = useState(false)

  const [analytics, setAnalytics] = useState<any>(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(true)
  const [contentLoading, setContentLoading] = useState(true)
  const [recentItems, setRecentItems] = useState<any[]>([])
  const [failedUploads, setFailedUploads] = useState<{ id: string; title: string; type: string; error: string }[]>([])

  const [prePublishScore, setPrePublishScore] = useState<any>(null)
  const [prePublishLoading, setPrePublishLoading] = useState(false)
  const [titleResult, setTitleResult] = useState<any>(null)
  const [titleLoading, setTitleLoading] = useState(false)
  const [thumbnails, setThumbnails] = useState<any>(null)
  const [thumbLoading, setThumbLoading] = useState(false)
  const [bestPostTime, setBestPostTime] = useState<any>(null)
  const [bestPostTimeLoading, setBestPostTimeLoading] = useState(true)
  const [hashtags, setHashtags] = useState<any>(null)
  const [hashtagLoading, setHashtagLoading] = useState(false)
  const [creatorHealth, setCreatorHealth] = useState<any>(null)
  const [creatorHealthLoading, setCreatorHealthLoading] = useState(true)
  const [dupData, setDupData] = useState<any>(null)
  const [dupLoading, setDupLoading] = useState(false)
  const [qualityData, setQualityData] = useState<any>(null)
  const [qualityLoading, setQualityLoading] = useState(false)

  const [missions, setMissions] = useState<any[]>([])
  const [missionsLoading, setMissionsLoading] = useState(true)
  const [levelData, setLevelData] = useState<any>(null)
  const [levelLoading, setLevelLoading] = useState(true)
  const [streakData, setStreakData] = useState<any>(null)
  const [streakLoading, setStreakLoading] = useState(true)
  const [insights, setInsights] = useState<any[]>([])
  const [insightsLoading, setInsightsLoading] = useState(true)
  const [goals, setGoals] = useState<any[]>([])
  const [goalsLoading, setGoalsLoading] = useState(true)
  const [achievements, setAchievements] = useState<any[]>([])
  const [achievementsLoading, setAchievementsLoading] = useState(true)
  const [heatmapData, setHeatmapData] = useState<any>(null)
  const [heatmapLoading, setHeatmapLoading] = useState(true)
  const [retentionData, setRetentionData] = useState<any>(null)
  const [retentionLoading, setRetentionLoading] = useState(true)
  const [replySuggestions, setReplySuggestions] = useState<any[]>([])
  const [replyLoading, setReplyLoading] = useState(false)
  const [replyComment, setReplyComment] = useState('')

  const userId = user?.uid || ''

  useEffect(() => {
    const sub = pathname.split('/').pop()
    if (sub === 'post') setActiveCard('post')
    else if (sub === 'video') setActiveCard('video')
    else if (sub === 'short') setActiveCard('short')
    else if (sub === 'live') setActiveCard('live')
  }, [pathname])

  useEffect(() => {
    const draft = loadDraft()
    if (draft && draft.title) setShowDraftPrompt(true)
  }, [loadDraft])

  useEffect(() => {
    const combined = { postForm, videoForm, shortForm, liveForm, videoQuality }
    const timer = setInterval(() => {
      saveDraft(combined)
      saveDraftVersion({ postForm, videoForm, shortForm, liveForm, videoQuality })
    }, 5000)
    return () => clearInterval(timer)
  }, [postForm, videoForm, shortForm, liveForm, videoQuality, saveDraft, saveDraftVersion])

  useEffect(() => {
    getCreatorAnalytics()
      .then(setAnalytics)
      .catch(() => {})
      .finally(() => setAnalyticsLoading(false))
    getBestPostTime()
      .then(setBestPostTime)
      .catch(() => {})
      .finally(() => setBestPostTimeLoading(false))
    getCreatorHealth()
      .then(setCreatorHealth)
      .catch(() => {})
      .finally(() => setCreatorHealthLoading(false))
    getDailyMissions()
      .then(setMissions)
      .catch(() => {})
      .finally(() => setMissionsLoading(false))
    getCreatorLevel()
      .then(setLevelData)
      .catch(() => {})
      .finally(() => setLevelLoading(false))
    getStreak()
      .then(setStreakData)
      .catch(() => {})
      .finally(() => setStreakLoading(false))
    getGrowthCoachInsights()
      .then(setInsights)
      .catch(() => {})
      .finally(() => setInsightsLoading(false))
    getCreatorGoals()
      .then(setGoals)
      .catch(() => {})
      .finally(() => setGoalsLoading(false))
    getAchievements()
      .then(setAchievements)
      .catch(() => {})
      .finally(() => setAchievementsLoading(false))
    getCreatorHeatmap()
      .then(setHeatmapData)
      .catch(() => {})
      .finally(() => setHeatmapLoading(false))
    checkRetention()
      .then(setRetentionData)
      .catch(() => {})
      .finally(() => setRetentionLoading(false))
  }, [])

  const activeContentType = activeCard === 'post' ? 'post' : activeCard === 'video' ? 'video' : activeCard === 'short' ? 'short' : 'live'
  const activeForm = activeCard === 'post' ? postForm : activeCard === 'video' ? videoForm : activeCard === 'short' ? shortForm : liveForm
  const activeFile = activeCard === 'post' ? postImage : activeCard === 'video' ? videoFile : activeCard === 'short' ? shortFile : liveThumbnail

  useEffect(() => {
    const forms: Record<string, any> = { post: postForm, video: videoForm, short: shortForm, live: liveForm }
    const f = forms[activeContentType]
    if (!f?.title?.trim()) { setDupData(null); return }
    const timer = setTimeout(() => handleCheckDuplication(f, activeContentType), 800)
    return () => clearTimeout(timer)
  }, [activeCard, postForm.title, videoForm.title, shortForm.title, liveForm.title, postForm.description, videoForm.description, liveForm.description])

  useEffect(() => {
    if (activeCard === 'video' && videoFile) {
      handleQualityCheck('video', videoFile, videoForm)
    } else if (activeCard === 'post' && postImage) {
      handleQualityCheck('image', postImage, postForm)
    }
  }, [videoFile, postImage])

  useEffect(() => {
    setContentLoading(true)
    getMyContent({ page_size: 8 })
      .then(res => setRecentItems(res.data || []))
      .catch(() => {})
      .finally(() => setContentLoading(false))
  }, [])

  const showSuccess = useCallback((msg: string) => {
    setSuccessMsg(msg)
    setTimeout(() => setSuccessMsg(''), 4000)
  }, [])

  const showError = useCallback((msg: string) => {
    setErrorMsg(msg)
    setTimeout(() => setErrorMsg(''), 4000)
  }, [])

  const handleAiAssist = useCallback(async (form: any) => {
    setAiLoading(true)
    try {
      const res = await contentOptimize({
        title: form.title,
        description: form.description,
        tags: form.tags ? form.tags.split(',').map((t: string) => t.trim()).filter(Boolean) : undefined,
        category: form.category,
      })
      setAiResult(res)
    } catch { setAiResult(null) }
    finally { setAiLoading(false) }
  }, [])

  const handlePrePublishScore = useCallback(async (form: any, contentType: string) => {
    setPrePublishLoading(true)
    try {
      const res = await prepublishScore({
        title: form.title, description: form.description, category: form.category, contentType,
        tags: form.tags ? form.tags.split(',').map((t: string) => t.trim()).filter(Boolean) : undefined,
      })
      setPrePublishScore(res)
    } catch { setPrePublishScore(null) }
    finally { setPrePublishLoading(false) }
  }, [])

  const handleOptimizeTitle = useCallback(async (title: string, category?: string) => {
    setTitleLoading(true)
    try {
      const res = await optimizeTitle({ title, category })
      setTitleResult(res)
    } catch { setTitleResult(null) }
    finally { setTitleLoading(false) }
  }, [])

  const handleGenerateThumbnails = useCallback(async () => {
    setThumbLoading(true)
    try {
      const res = await generateThumbnails(undefined, 'cinematic')
      setThumbnails(res.options || [])
    } catch { setThumbnails(null) }
    finally { setThumbLoading(false) }
  }, [])

  const handleGenerateHashtags = useCallback(async (form: any) => {
    setHashtagLoading(true)
    try {
      const res = await generateHashtags({ title: form.title, description: form.description, category: form.category })
      setHashtags(res.hashtags || [])
    } catch { setHashtags(null) }
    finally { setHashtagLoading(false) }
  }, [])

  const handleCheckDuplication = useCallback(async (form: any, contentType: string) => {
    setDupLoading(true)
    try {
      const res = await checkDuplication({ title: form.title, description: form.description, contentType })
      setDupData(res)
    } catch { setDupData(null) }
    finally { setDupLoading(false) }
  }, [])

  const handleQualityCheck = useCallback(async (contentType: string, file: File | null, form: any) => {
    setQualityLoading(true)
    try {
      const res = await checkContentQuality({
        contentType, title: form.title, description: form.description,
        fileSize: file?.size, fileType: file?.type,
      })
      setQualityData(res)
    } catch { setQualityData(null) }
    finally { setQualityLoading(false) }
  }, [])

  const handleClaimMission = useCallback(async (id: string) => {
    try {
      await claimMissionReward(id)
      setMissions(prev => prev.map(m => m.id === id ? { ...m, completed: true } : m))
      getCreatorLevel().then(setLevelData).catch(() => {})
    } catch { /* noop */ }
  }, [])

  const handleRefreshInsights = useCallback(async () => {
    setInsightsLoading(true)
    try { const res = await getGrowthCoachInsights(); setInsights(res) } catch { /* noop */ }
    finally { setInsightsLoading(false) }
  }, [])

  const handleGenerateReply = useCallback(async (tone?: string) => {
    if (!replyComment.trim()) return
    setReplyLoading(true)
    try {
      const res = await suggestCommentReply(replyComment, tone || 'casual')
      setReplySuggestions(res)
    } catch { setReplySuggestions([]) }
    finally { setReplyLoading(false) }
  }, [replyComment])

  const handleSelectReply = useCallback((text: string) => {
    navigator.clipboard.writeText(text).then(() => {})
  }, [])

  const handleDismissRetention = useCallback(async () => {
    setRetentionData((prev: any) => prev ? { ...prev, isWarning: false } : null)
  }, [])

  const doRetry = useCallback(async (type: string, formData: any, file: File | null, thumb: File | null, id: string) => {
    setFailedUploads(prev => prev.filter(f => f.id !== id))
    setUploading(true)
    try {
      if (type === 'post') {
        let image_url = ''
        if (file) {
          const media = await uploadFile(file)
          image_url = media.id
        }
        await createPost({
          title: formData.title, description: formData.description, image_url,
          tags: formData.tags?.split(',').map((t: string) => t.trim()).filter(Boolean) || [],
          category: formData.category || undefined,
        })
        showSuccess('Post published!')
      } else if (type === 'video') {
        if (!file) return
        const pi = setInterval(() => setUploadProgress(p => Math.min(p + 15, 90)), 500)
        await uploadVideo(formData.title, formData.description, formData.category || 'general', file)
        clearInterval(pi)
        setUploadProgress(100)
        showSuccess('Video uploaded!')
      } else if (type === 'short') {
        if (!file) return
        await uploadShort(formData.title, file, formData.tags?.split(',').map((t: string) => t.trim()).filter(Boolean) || [])
        showSuccess('Short uploaded!')
      }
      setRecentItems(prev => [{ id: `opt-${Date.now()}`, title: formData.title, type, views: 0, engagement_rate: 0, created_at: new Date().toISOString() }, ...prev])
    } catch (e: any) {
      const errMsg = e?.message || 'Upload failed'
      setFailedUploads(prev => [...prev, { id, title: formData.title, type, error: errMsg }])
    }
    finally { setUploading(false); setUploadProgress(0) }
  }, [showSuccess, showError])

  const handleCreatePost = async () => {
    if (!postForm.title.trim()) { showError('Title is required'); return }
    setUploading(true); setUploadProgress(0)
    setRecentItems(prev => [{ id: `opt-${Date.now()}`, title: postForm.title, type: 'post', description: postForm.description, tags: postForm.tags, views: 0, engagement_rate: 0, created_at: new Date().toISOString() }, ...prev])
    try {
      let image_url = ''
      if (postImage) {
        const media = await uploadFile(postImage)
        image_url = media.id
      }
      await createPost({
        title: postForm.title, description: postForm.description, image_url,
        tags: postForm.tags.split(',').map(t => t.trim()).filter(Boolean),
        category: postForm.category || undefined,
      })
      showSuccess('Post published!')
      setPostForm({ title: '', description: '', category: '', tags: '' })
      setPostImage(null); clearDraft()
    } catch (e: any) {
      const id = `fail-${Date.now()}`
      setFailedUploads(prev => [...prev, { id, title: postForm.title, type: 'post', error: e?.message || 'Failed to create post' }])
    }
    finally { setUploading(false) }
  }

  const handleUploadVideo = async () => {
    if (!videoForm.title.trim()) { showError('Title is required'); return }
    if (!videoFile) { showError('Select a video file'); return }
    setUploading(true); setUploadProgress(0)
    const title = videoForm.title
    const category = videoForm.category
    const desc = videoForm.description
    setRecentItems(prev => [{ id: `opt-${Date.now()}`, title, type: 'video', views: 0, engagement_rate: 0, created_at: new Date().toISOString(), thumbnail_url: videoThumb ? URL.createObjectURL(videoThumb) : undefined }, ...prev])
    try {
      const pi = setInterval(() => setUploadProgress(p => Math.min(p + 15, 90)), 500)
      await uploadVideo(title, desc, category || 'general', videoFile)
      clearInterval(pi); setUploadProgress(100)
      showSuccess('Video uploaded!')
      setVideoForm({ title: '', description: '', category: '', tags: '' }); setVideoFile(null); setVideoThumb(null)
    } catch (e: any) {
      const id = `fail-${Date.now()}`
      setFailedUploads(prev => [...prev, { id, title, type: 'video', error: e?.message || 'Failed to upload video' }])
    }
    finally { setUploading(false); setUploadProgress(0) }
  }

  const handleUploadShort = async () => {
    if (!shortForm.title.trim()) { showError('Title is required'); return }
    if (!shortFile) { showError('Select a short video'); return }
    setUploading(true)
    const title = shortForm.title
    setRecentItems(prev => [{ id: `opt-${Date.now()}`, title, type: 'short', views: 0, engagement_rate: 0, created_at: new Date().toISOString() }, ...prev])
    try {
      await uploadShort(title, shortFile, shortForm.tags.split(',').map(t => t.trim()).filter(Boolean))
      showSuccess('Short uploaded!')
      setShortForm({ title: '', tags: '' }); setShortFile(null)
    } catch (e: any) {
      const id = `fail-${Date.now()}`
      setFailedUploads(prev => [...prev, { id, title, type: 'short', error: e?.message || 'Failed to upload short' }])
    }
    finally { setUploading(false) }
  }

  const handleStartLive = async () => {
    if (!liveForm.title.trim()) { showError('Stream title is required'); return }
    setUploading(true)
    try {
      const stream = await startLiveStream({ title: liveForm.title, description: liveForm.description })
      setLiveKey(stream.stream_key || `7963-${Date.now()}`)
      showSuccess('Stream started! Key generated.')
    } catch { showError('Failed to start stream') }
    finally { setUploading(false) }
  }

  const handleScheduleLive = async () => {
    if (!liveForm.title.trim()) { showError('Stream title is required'); return }
    if (!liveForm.scheduled_at) { showError('Select a date/time'); return }
    setUploading(true)
    try {
      await scheduleLiveStream({
        title: liveForm.title,
        description: liveForm.description,
        scheduled_at: liveForm.scheduled_at,
        category: liveForm.category,
      })
      showSuccess('Live stream scheduled!')
    } catch { showError('Failed to schedule stream') }
    finally { setUploading(false) }
  }

  const copyLiveKey = useCallback(() => {
    if (liveKey) navigator.clipboard.writeText(liveKey).then(() => showSuccess('Stream key copied!'))
  }, [liveKey, showSuccess])

  const handleDismissDraft = useCallback(() => {
    clearDraft()
    setShowDraftPrompt(false)
  }, [clearDraft])

  const handleRestoreDraft = useCallback(() => {
    const draft = loadDraft()
    if (draft) {
      if (draft.postForm) setPostForm(draft.postForm)
      if (draft.videoForm) setVideoForm(draft.videoForm)
      if (draft.shortForm) setShortForm(draft.shortForm)
      if (draft.liveForm) setLiveForm(draft.liveForm)
      if (draft.videoQuality) setVideoQuality(draft.videoQuality)
    }
    setShowDraftPrompt(false)
  }, [loadDraft])

  const filteredContent = recentItems.filter(c => {
    const t = (c.type || c.content_type || '').toLowerCase()
    return activeTab === 'posts' ? t === 'post' : activeTab === 'videos' ? t === 'video' : activeTab === 'shorts' ? t === 'short' : t === 'live'
  })

  const motionProps = {
    initial: { opacity: 0, y: 20 },
    whileHover: { scale: 1.02 },
    transition: { duration: 0.3 },
  }

  const renderCard = (type: CreatorCard, icon: string, title: string, desc: string) => (
    <motion.div {...motionProps}>
      <button
        onClick={() => setActiveCard(activeCard === type ? null : type)}
        className={`w-full glass-card text-left transition-all duration-300 ${
          activeCard === type ? 'ring-1 ring-white/30 border-white/20' : ''
        }`}
      >
        <div className="flex items-start gap-4">
          <div className="w-14 h-14 rounded-2xl bg-white/[0.04] border border-white/10 flex items-center justify-center text-2xl shrink-0">
            {icon}
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="text-lg font-bold text-white mb-1">{title}</h3>
            <p className="text-sm text-white/40">{desc}</p>
          </div>
          <svg className={`w-5 h-5 text-white/30 transition-transform duration-300 ${activeCard === type ? 'rotate-180' : ''}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="6 9 12 15 18 9" />
          </svg>
        </div>

        <AnimatePresence>
          {activeCard === type && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.3 }}
              className="mt-6 pt-6 border-t border-white/10 space-y-4 overflow-hidden"
            >
              {type === 'post' && (
                <>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Post title" value={postForm.title} onChange={e => { setPostForm(p => ({ ...p, title: e.target.value })); setDupData(null) }} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <SmartTitleOptimizer onOptimize={() => handleOptimizeTitle(postForm.title, postForm.category)} loading={titleLoading} result={titleResult} />
                  </div>
                  <DuplicationWarning data={dupData} loading={dupLoading} />
                  <textarea placeholder="Write your post..." value={postForm.description} onChange={e => setPostForm(p => ({ ...p, description: e.target.value }))} rows={3} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
                  <LivePreview file={postImage} type="image" />
                  <div className="flex gap-3 items-start">
                    <div className="flex-1">
                      <DragDropZone onFile={setPostImage} accept="image/jpeg,image/png,image/webp" label="Drop image or click" file={postImage} mediaType="image" />
                    </div>
                    <select value={postForm.category} onChange={e => setPostForm(p => ({ ...p, category: e.target.value }))} className="w-40 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="">Category</option>
                      {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                  </div>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Tags (comma separated)" value={postForm.tags} onChange={e => setPostForm(p => ({ ...p, tags: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <HashtagEngine onGenerate={() => handleGenerateHashtags(postForm)} loading={hashtagLoading} hashtags={hashtags} />
                  </div>
                  <PrePublishScore score={prePublishScore} loading={prePublishLoading} onRefresh={() => handlePrePublishScore(postForm, 'post')} />
                  <div className="flex items-center justify-between">
                    <AIAssistPanel onOptimize={() => handleAiAssist(postForm)} loading={aiLoading} result={aiResult} />
                    <button onClick={handleCreatePost} disabled={uploading || !postForm.title.trim()} className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                      {uploading ? 'Publishing...' : 'Publish Post'}
                    </button>
                  </div>
                </>
              )}

              {type === 'video' && (
                <>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Video title" value={videoForm.title} onChange={e => { setVideoForm(p => ({ ...p, title: e.target.value })); setDupData(null) }} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <SmartTitleOptimizer onOptimize={() => handleOptimizeTitle(videoForm.title, videoForm.category)} loading={titleLoading} result={titleResult} />
                  </div>
                  <DuplicationWarning data={dupData} loading={dupLoading} />
                  <textarea placeholder="Description..." value={videoForm.description} onChange={e => setVideoForm(p => ({ ...p, description: e.target.value }))} rows={2} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
                  <LivePreview file={videoFile} type="video" />
                  <div className="flex gap-3">
                    <div className="flex-1">
                      <DragDropZone onFile={setVideoFile} accept="video/mp4,video/quicktime,video/x-msvideo,video/webm" label="Drop MP4 or click" file={videoFile} mediaType="video" />
                    </div>
                    <div className="w-28 flex flex-col gap-1">
                      <button onClick={() => videoThumbRef.current?.click()} className="flex-1 px-2 py-4 rounded-xl bg-white/[0.04] border border-dashed border-white/10 hover:border-white/20 text-white/40 hover:text-white/60 text-xs transition-all text-center">
                        {videoThumb ? 'Thumb' : 'Thumbnail'}
                      </button>
                      <AutoThumbnailAI onGenerate={handleGenerateThumbnails} loading={thumbLoading} thumbnails={thumbnails} />
                      <input ref={videoThumbRef} type="file" accept="image/*" className="hidden" onChange={e => setVideoThumb(e.target.files?.[0] || null)} />
                    </div>
                  </div>
                  <div className="flex gap-3">
                    <select value={videoForm.category} onChange={e => setVideoForm(p => ({ ...p, category: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="">Category</option>
                      {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                    <select value={videoQuality} onChange={e => setVideoQuality(e.target.value)} className="w-28 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="Auto">Auto</option>
                      <option value="1080p">1080p</option>
                      <option value="720p">720p</option>
                      <option value="480p">480p</option>
                    </select>
                  </div>
                  <div className="flex gap-2">
                    <div className="flex-1">
                      <input type="text" placeholder="Tags (comma separated)" value={videoForm.tags} onChange={e => setVideoForm(p => ({ ...p, tags: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <HashtagEngine onGenerate={() => handleGenerateHashtags(videoForm)} loading={hashtagLoading} hashtags={hashtags} />
                  </div>
                  {videoFile && <QualityCheck data={qualityData} loading={qualityLoading} />}
                  {uploading && <UploadProgress progress={uploadProgress} />}
                  <PrePublishScore score={prePublishScore} loading={prePublishLoading} onRefresh={() => handlePrePublishScore(videoForm, 'video')} />
                  <div className="flex items-center justify-between">
                    <AIAssistPanel onOptimize={() => handleAiAssist(videoForm)} loading={aiLoading} result={aiResult} />
                    <button
                      onClick={handleUploadVideo}
                      disabled={uploading || !videoForm.title.trim() || !videoFile}
                      className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                    >
                      {uploading ? `Uploading ${uploadProgress}%` : 'Upload Video'}
                    </button>
                  </div>
                </>
              )}

              {type === 'short' && (
                <>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Short title" value={shortForm.title} onChange={e => { setShortForm(p => ({ ...p, title: e.target.value })); setDupData(null) }} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <SmartTitleOptimizer onOptimize={() => handleOptimizeTitle(shortForm.title)} loading={titleLoading} result={titleResult} />
                  </div>
                  <DuplicationWarning data={dupData} loading={dupLoading} />
                  <LivePreview file={shortFile} type="short" />
                  <div className="flex items-center gap-3 p-4 rounded-xl bg-white/[0.04] border border-dashed border-white/10">
                    <div className="flex-1">
                      <DragDropZone onFile={setShortFile} accept="video/mp4,video/quicktime,video/webm" label="Drop short or click (max 60s)" file={shortFile} mediaType="short" />
                    </div>
                    <span className="text-[10px] text-white/25 font-mono">MAX 60s</span>
                  </div>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Tags (comma separated)" value={shortForm.tags} onChange={e => setShortForm(p => ({ ...p, tags: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <HashtagEngine onGenerate={() => handleGenerateHashtags(shortForm)} loading={hashtagLoading} hashtags={hashtags} />
                  </div>
                  <PrePublishScore score={prePublishScore} loading={prePublishLoading} onRefresh={() => handlePrePublishScore(shortForm, 'short')} />
                  <div className="flex items-center justify-between">
                    <AIAssistPanel onOptimize={() => handleAiAssist(shortForm)} loading={aiLoading} result={aiResult} />
                    <button onClick={handleUploadShort} disabled={uploading || !shortForm.title.trim() || !shortFile} className="px-8 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                      {uploading ? 'Uploading...' : 'Upload Short'}
                    </button>
                  </div>
                </>
              )}

              {type === 'live' && (
                <>
                  <div className="flex gap-2 items-start">
                    <div className="flex-1">
                      <input type="text" placeholder="Stream title" value={liveForm.title} onChange={e => setLiveForm(p => ({ ...p, title: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                    <SmartTitleOptimizer onOptimize={() => handleOptimizeTitle(liveForm.title, liveForm.category)} loading={titleLoading} result={titleResult} />
                  </div>
                  <textarea placeholder="Description..." value={liveForm.description} onChange={e => setLiveForm(p => ({ ...p, description: e.target.value }))} rows={2} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm resize-none" />
                  <LivePreview file={liveThumbnail} type="live" />
                  <DragDropZone onFile={setLiveThumbnail} accept="image/jpeg,image/png,image/webp" label="Drop thumbnail or click" file={liveThumbnail} mediaType="image" />
                  <div className="flex gap-3">
                    <select value={liveForm.category} onChange={e => setLiveForm(p => ({ ...p, category: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="">Category</option>
                      {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                    </select>
                    <select value={liveQuality} onChange={e => setLiveQuality(e.target.value)} className="w-24 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="Auto">Auto</option>
                      <option value="1080p">1080p</option>
                      <option value="720p">720p</option>
                      <option value="480p">480p</option>
                    </select>
                    <select value={liveLatency} onChange={e => setLiveLatency(e.target.value)} className="w-32 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                      <option value="ultra-low">Ultra Low</option>
                      <option value="normal">Normal</option>
                      <option value="high">High Quality</option>
                    </select>
                  </div>
                  <select value={liveForm.privacy} onChange={e => setLiveForm(p => ({ ...p, privacy: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm">
                    <option value="public">Public</option>
                    <option value="private">Private</option>
                  </select>
                  {liveKey && (
                    <div className="p-3 rounded-xl bg-white/[0.04] border border-white/10">
                      <div className="flex items-center justify-between mb-1">
                        <p className="text-[10px] text-white/30 uppercase tracking-wider">Stream Key</p>
                        <button onClick={copyLiveKey} className="text-[10px] text-white/40 hover:text-white/70 transition-colors">Copy</button>
                      </div>
                      <p className="text-sm font-mono text-white/80 break-all">{liveKey}</p>
                    </div>
                  )}
                  <div className="flex gap-3 items-center">
                    <input type="text" placeholder="Invite co-host (username)" value={liveForm.co_host} onChange={e => setLiveForm(p => ({ ...p, co_host: e.target.value }))} className="flex-1 px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/80 placeholder-white/25 focus:outline-none focus:border-white/20 text-sm" />
                    <label className="flex items-center gap-2 text-xs text-white/40 cursor-pointer">
                      <input type="checkbox" checked={liveForm.telemetry} onChange={e => setLiveForm(p => ({ ...p, telemetry: e.target.checked }))} className="accent-white" />
                      Telemetry
                    </label>
                  </div>
                  <div className="flex gap-3">
                    <div className="flex-1">
                      <p className="text-[10px] text-white/30 uppercase tracking-wider mb-1">Schedule</p>
                      <input type="datetime-local" value={liveForm.scheduled_at} onChange={e => setLiveForm(p => ({ ...p, scheduled_at: e.target.value }))} className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white/60 focus:outline-none focus:border-white/20 text-sm" />
                    </div>
                  </div>
                  <div className="flex gap-3">
                    <button onClick={handleStartLive} disabled={uploading || !liveForm.title.trim()} className="flex-1 py-3 rounded-xl bg-white text-black font-semibold text-sm hover:shadow-[0_0_30px_rgba(255,255,255,0.1)] transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                      {uploading ? 'Starting...' : 'Go Live'}
                    </button>
                    <button onClick={handleScheduleLive} disabled={uploading || !liveForm.title.trim() || !liveForm.scheduled_at} className="flex-1 py-3 rounded-xl border border-white/10 text-white/50 hover:text-white hover:border-white/20 text-sm transition-all disabled:opacity-40 disabled:cursor-not-allowed">
                      Schedule Live
                    </button>
                  </div>
                </>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </button>
    </motion.div>
  )

  return (
    <div className="min-h-screen bg-black pt-20 pb-12">
      <div className="grain-overlay" />

      <div className="sticky top-0 z-30 bg-black/80 backdrop-blur-xl border-b border-white/5 mb-8">
        <div className="max-w-[1440px] mx-auto px-6">
          <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="flex items-center justify-between h-16">
            <div className="flex items-center gap-4">
              <div className="relative w-9 h-9">
                <div className="absolute inset-0 bg-white/10 rounded-full blur-md" />
                <svg viewBox="0 0 100 100" className="w-full h-full relative animate-spin-slow" style={{ animationDuration: '10s' }}>
                  <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="white" />
                </svg>
              </div>
              <div>
                <h1 className="text-base font-bold text-white tracking-tight">Creator Studio</h1>
                <p className="text-[10px] text-white/30 -mt-0.5">Create, schedule, and manage your content</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <button className="relative w-9 h-9 rounded-full bg-white/[0.04] border border-white/10 flex items-center justify-center hover:bg-white/[0.08] transition-all">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/50">
                  <path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" /><path d="M13.73 21a2 2 0 01-3.46 0" />
                </svg>
                <span className="absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full bg-white" />
              </button>
              {user?.photoURL ? (
                <img src={user.photoURL} alt="" className="w-8 h-8 rounded-full ring-1 ring-white/20" />
              ) : (
                <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center text-xs font-bold text-white/60">
                  {user?.displayName?.charAt(0) || '?'}
                </div>
              )}
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-[1440px] mx-auto px-6">
        <RetryBar items={failedUploads} onRetry={(id) => {
          const item = failedUploads.find(f => f.id === id)
          if (!item) return
          const formMap: Record<string, any> = { post: postForm, video: videoForm, short: shortForm, live: liveForm }
          const fileMap: Record<string, File | null> = { post: postImage, video: videoFile, short: shortFile, live: null }
          const thumbMap: Record<string, File | null> = { post: null, video: videoThumb, short: null, live: liveThumbnail }
          doRetry(item.type, formMap[item.type], fileMap[item.type], thumbMap[item.type], id)
        }} />

        <AnimatePresence>
          {showDraftPrompt && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mb-6 p-4 rounded-xl bg-white/[0.06] border border-white/15 overflow-hidden"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-white/70">You have an unfinished draft</p>
                <div className="flex gap-3">
                  <button onClick={handleDismissDraft} className="px-4 py-2 rounded-lg border border-white/10 text-white/40 hover:text-white/60 text-xs transition-all">Delete</button>
                  <button onClick={handleRestoreDraft} className="px-4 py-2 rounded-lg bg-white text-black font-semibold text-xs hover:shadow-[0_0_20px_rgba(255,255,255,0.1)] transition-all">Continue</button>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <RetentionBanner data={retentionData} loading={retentionLoading} onDismiss={handleDismissRetention} />

        {successMsg && (
          <div className="mb-6 p-4 rounded-xl bg-white/[0.06] border border-white/15 text-white/80 text-sm animate-fade-in">
            {successMsg}
          </div>
        )}
        {errorMsg && (
          <div className="mb-6 p-4 rounded-xl bg-white/[0.04] border border-white/10 text-white/50 text-sm animate-fade-in">
            {errorMsg}
          </div>
        )}

        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mb-8 space-y-4">
          <div className="flex items-center gap-3 flex-wrap">
            <StreakDisplay data={streakData} loading={streakLoading} />
            <div className="flex-1 min-w-[200px]">
              <CreatorLevel data={levelData} loading={levelLoading} />
            </div>
          </div>
          <DailyMissions missions={missions} loading={missionsLoading} onClaim={handleClaimMission} />
        </motion.div>

        <div className="flex gap-8">
          <div className="flex-1 min-w-0 space-y-5">
            {renderCard('post', '\u{1F4DD}', 'Create Post', 'Share text, images, and updates with your audience')}
            {renderCard('video', '\u{1F3A5}', 'Upload Video', 'Upload MP4 videos with thumbnails and descriptions')}
            {renderCard('short', '\u{1F4F1}', 'Upload Short', 'Vertical videos up to 60 seconds — quick hits')}
            {renderCard('live', '\u{1F534}', 'Go Live', 'Live stream with real-time audience engagement')}
          </div>

          <div className="hidden lg:block w-[260px] shrink-0 space-y-4">
            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.4, delay: 0.1 }} className="glass-card sticky top-24">
              {analyticsLoading ? (
                <div className="space-y-4">
                  <Skeleton className="h-4 w-24" />
                  {[1,2,3,4,5].map(i => <Skeleton key={i} className="h-5 w-full" />)}
                  <Skeleton className="h-px w-full my-5" />
                  <Skeleton className="h-4 w-16 mb-3" />
                  <Skeleton className="h-3 w-full" />
                  <Skeleton className="h-3 w-3/4" />
                  <Skeleton className="h-3 w-5/6" />
                </div>
              ) : (
                <>
                  <h4 className="text-xs font-semibold uppercase tracking-widest text-white/40 mb-5">Creator Analytics</h4>
                  <div className="space-y-4">
                    {[
                      { label: 'Followers', value: analytics?.followers?.toLocaleString() || '0' },
                      { label: 'Total Views', value: analytics?.total_views?.toLocaleString() || '0' },
                      { label: 'Engagement', value: analytics?.engagement_rate ? `${(analytics.engagement_rate * 100).toFixed(1)}%` : '0%' },
                      { label: 'Viral Score', value: analytics?.viral_score ? `${(analytics.viral_score * 100).toFixed(0)}%` : '0%' },
                      { label: 'Videos', value: analytics?.videos_count?.toString() || '0' },
                      { label: 'Shorts', value: analytics?.shorts_count?.toString() || '0' },
                    ].map(s => (
                      <div key={s.label} className="flex items-center justify-between">
                        <span className="text-sm text-white/40">{s.label}</span>
                        <span className="text-sm font-bold font-mono text-white">{s.value}</span>
                      </div>
                    ))}
                  </div>
                  <div className="my-4 h-px bg-white/5" />
                  <CreatorHealth data={creatorHealth} loading={creatorHealthLoading} />
                  <div className="my-4 h-px bg-white/5" />
                  <GrowthCoach insights={insights} loading={insightsLoading} onRefresh={handleRefreshInsights} />
                </>
              )}
            </motion.div>
            <BestPostTimeDisplay data={bestPostTime} loading={bestPostTimeLoading} />
            <div className="space-y-3">
              <GoalTracker goals={goals} loading={goalsLoading} />
            </div>
            <div className="glass-card sticky top-24">
              <SmartDraftHistory
                versions={getDraftVersions()}
                onRestore={(index) => {
                  const v = restoreDraftVersion(index)
                  if (v) {
                    if (v.postForm) setPostForm(v.postForm)
                    if (v.videoForm) setVideoForm(v.videoForm)
                    if (v.shortForm) setShortForm(v.shortForm)
                    if (v.liveForm) setLiveForm(v.liveForm)
                    if (v.videoQuality) setVideoQuality(v.videoQuality)
                  }
                }}
                onClear={clearDraftVersions}
              />
            </div>
          </div>
        </div>

        <div className="mt-12">
          <h2 className="section-title !text-xl mb-6">Recent Content</h2>
          <div className="flex gap-6 mb-6 border-b border-white/10">
            {(['posts', 'videos', 'shorts', 'live'] as ContentTab[]).map(tab => (
              <button key={tab} onClick={() => setActiveTab(tab)} className={`tab capitalize ${activeTab === tab ? 'active' : ''}`}>
                {tab}
              </button>
            ))}
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {contentLoading ? (
              Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="glass-card !p-0 overflow-hidden">
                  <Skeleton className="h-32 w-full !rounded-none" />
                  <div className="p-4 space-y-2">
                    <Skeleton className="h-4 w-3/4" />
                    <Skeleton className="h-3 w-full" />
                  </div>
                </div>
              ))
            ) : filteredContent.length === 0 ? (
              <div className="col-span-full text-center py-12">
                <p className="text-white/20 text-sm">No {activeTab.slice(0, -1)} yet. Create your first one!</p>
              </div>
            ) : (
              filteredContent.map(item => (
                <motion.div
                  key={item.id || item.content_id}
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ duration: 0.3 }}
                  className="glass-card !p-0 overflow-hidden group hover:scale-[1.02] transition-all duration-300"
                >
                  <div className="h-32 bg-white/[0.03] flex items-center justify-center relative">
                    {item.thumbnail_url ? (
                      <img src={item.thumbnail_url} alt="" className="w-full h-full object-cover" />
                    ) : (
                      <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-white/15">
                        {(item.type || item.content_type) === 'video' ? <><polygon points="23 7 16 12 23 17 23 7" /><rect x="1" y="5" width="15" height="14" rx="2" ry="2" /></> :
                         (item.type || item.content_type) === 'short' ? <><rect x="3" y="1" width="18" height="22" rx="3" /><line x1="10" y1="6" x2="16" y2="10" /><line x1="10" y1="10" x2="16" y2="6" /></> :
                         (item.type || item.content_type) === 'live' ? <><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06A1.65 1.65 0 0019.32 9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z" /></>
                         : <><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" /></>}
                      </svg>
                    )}
                    {(item.type || item.content_type) === 'live' && (
                      <span className="absolute top-2 left-2 px-1.5 py-0.5 rounded bg-red-500/80 text-[8px] text-white font-semibold">LIVE</span>
                    )}
                    {item.viral_score && item.viral_score > 0.7 && (
                      <span className="absolute top-2 right-2 px-1.5 py-0.5 rounded bg-yellow-500/80 text-[8px] text-black font-semibold">VIRAL</span>
                    )}
                  </div>
                  <div className="p-4">
                    <h5 className="text-sm font-semibold text-white/80 truncate">{item.title}</h5>
                    <div className="flex items-center justify-between mt-2 text-[10px] text-white/30">
                      <span>{item.views?.toLocaleString() || '0'} views</span>
                      <span>{item.engagement_rate ? `${(item.engagement_rate * 100).toFixed(1)}%` : '0%'}</span>
                      <span>{item.created_at ? new Date(item.created_at).toLocaleDateString() : 'recent'}</span>
                    </div>
                  </div>
                </motion.div>
              ))
            )}
        </div>
      </div>

      <div className="mt-12 space-y-8">
        <div>
          <h2 className="section-title !text-xl mb-6">{'\u{1F3C6}'} Growth & Progress</h2>
          <div className="grid lg:grid-cols-2 gap-6">
            <div className="glass-card">
              <AchievementGrid achievements={achievements} loading={achievementsLoading} />
            </div>
            <div className="glass-card">
              <CreatorHeatmap data={heatmapData} loading={heatmapLoading} />
            </div>
          </div>
        </div>
        <div className="glass-card max-w-md">
          <CommentReplyAI
            comment={replyComment}
            suggestions={replySuggestions}
            loading={replyLoading}
            onSelect={handleSelectReply}
            onGenerate={handleGenerateReply}
          />
          <div className="mt-2">
            <input
              type="text"
              placeholder="Paste a comment to get AI reply..."
              value={replyComment}
              onChange={e => setReplyComment(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-white/[0.04] border border-white/10 text-white/60 placeholder-white/20 text-xs focus:outline-none focus:border-white/20"
            />
          </div>
        </div>
      </div>

      <div className="fixed bottom-0 left-0 right-0 z-40 lg:hidden bg-black/90 backdrop-blur-xl border-t border-white/10">
        <div className="flex items-center justify-around h-14 px-4">
          {([
            { tab: 'posts' as ContentTab, icon: '📝', label: 'Posts' },
            { tab: 'videos' as ContentTab, icon: '🎥', label: 'Videos' },
            { tab: 'shorts' as ContentTab, icon: '📱', label: 'Shorts' },
            { tab: 'live' as ContentTab, icon: '🔴', label: 'Live' },
          ]).map(({ tab, icon, label }) => (
            <button
              key={tab}
              onClick={() => { setActiveTab(tab); setActiveCard(tab === 'posts' ? 'post' : tab === 'videos' ? 'video' : tab === 'shorts' ? 'short' : 'live') }}
              className={`flex flex-col items-center gap-0.5 px-3 py-1 rounded-lg transition-all ${
                activeTab === tab ? 'text-white' : 'text-white/30'
              }`}
            >
              <span className="text-lg">{icon}</span>
              <span className="text-[9px] font-medium">{label}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
    </div>
  )
}
