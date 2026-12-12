import { useCallback, useEffect, useState } from 'react'
import type { HubCampaign, PromotionChannel } from '../services/hubPromotions'

const DWELL_TIME_MS = 4500
/** How far the visitor must scroll, in viewport heights, before the popup shows. */
const SCROLL_TRIGGER_VIEWPORTS = 0.35
const STORAGE_PREFIX = 'diem-hub-promotion-dismissed'
/**
 * Phones, upright or sideways. On a small screen the popup covers most of the
 * page the visitor is reading, so it is not offered there at all.
 */
const SMALL_SCREEN_QUERY = '(max-width: 767px), (max-height: 500px)'

function useSmallScreen() {
  const [small, setSmall] = useState(() => window.matchMedia(SMALL_SCREEN_QUERY).matches)
  useEffect(() => {
    const query = window.matchMedia(SMALL_SCREEN_QUERY)
    const update = () => setSmall(query.matches)
    update()
    query.addEventListener('change', update)
    return () => query.removeEventListener('change', update)
  }, [])
  return small
}

function storageKey(campaign: HubCampaign, channel: PromotionChannel) {
  return `${STORAGE_PREFIX}:${channel}:${campaign.id}`
}

function wasDismissed(campaign: HubCampaign, channel: PromotionChannel) {
  try {
    const storedAt = Number(localStorage.getItem(storageKey(campaign, channel)))
    if (!Number.isFinite(storedAt)) return false
    const duration = campaign.dismissDays * 24 * 60 * 60 * 1000
    return duration > 0 && Date.now() - storedAt < duration
  } catch {
    return false
  }
}

function rememberDismissal(campaign: HubCampaign, channel: PromotionChannel) {
  try {
    localStorage.setItem(storageKey(campaign, channel), String(Date.now()))
  } catch {
    // Storage can be unavailable in private browsing; closing still works for this render.
  }
}

export function EditorialPopup({
  campaign,
  channel,
}: {
  campaign?: HubCampaign
  channel: PromotionChannel
}) {
  const [dwellComplete, setDwellComplete] = useState(false)
  const [scrollComplete, setScrollComplete] = useState(false)
  const [dismissed, setDismissed] = useState(() => campaign ? wasDismissed(campaign, channel) : true)
  const smallScreen = useSmallScreen()

  useEffect(() => {
    setDismissed(campaign ? wasDismissed(campaign, channel) : true)
    setDwellComplete(false)
    setScrollComplete(false)
  }, [campaign, channel])

  useEffect(() => {
    if (!campaign || dismissed || smallScreen) return
    const timer = window.setTimeout(() => setDwellComplete(true), DWELL_TIME_MS)
    return () => window.clearTimeout(timer)
  }, [campaign, dismissed, smallScreen])

  // A short scroll is enough to show the visitor is reading rather than
  // bouncing. Tying the popup to a section further down meant most visitors
  // reached the bottom of the page before it appeared, or never saw it.
  useEffect(() => {
    if (!campaign || dismissed || smallScreen) return
    const check = () => {
      if (window.scrollY >= window.innerHeight * SCROLL_TRIGGER_VIEWPORTS) {
        setScrollComplete(true)
        window.removeEventListener('scroll', check)
      }
    }
    check()
    window.addEventListener('scroll', check, { passive: true })
    return () => window.removeEventListener('scroll', check)
  }, [campaign, dismissed, smallScreen])

  const visible = Boolean(campaign && !dismissed && !smallScreen && dwellComplete && scrollComplete)
  const close = useCallback(() => {
    if (campaign) rememberDismissal(campaign, channel)
    setDismissed(true)
  }, [campaign, channel])

  useEffect(() => {
    if (!visible) return
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') close()
    }
    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [close, visible])

  if (!campaign || !visible) return null

  const external = /^https?:\/\//i.test(campaign.destination)

  return (
    <aside className="editorial-popup" role="dialog" aria-labelledby="editorial-popup-title">
      <button type="button" className="editorial-popup-close" onClick={close} aria-label="Dismiss featured update">
        <span aria-hidden="true">×</span>
      </button>
      {campaign.imageUrl && (
        <div className="editorial-popup-image">
          <img src={campaign.imageUrl} alt="" />
        </div>
      )}
      <div className="editorial-popup-content">
        <span>Featured update</span>
        <h2 id="editorial-popup-title">{campaign.title}</h2>
        <p>{campaign.description}</p>
        <a
          href={campaign.destination}
          target={external ? '_blank' : undefined}
          rel={external ? 'noreferrer' : undefined}
        >
          {campaign.ctaLabel}
          <span aria-hidden="true">→</span>
        </a>
      </div>
    </aside>
  )
}
