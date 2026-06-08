const STORAGE_KEY = 'aistock.watchlist.stocks'

function canUseStorage() {
  return typeof window !== 'undefined' && !!window.localStorage
}

function normalizeWatchlistStock(stock = {}) {
  const symbol = String(stock.symbol || '').trim()
  const name = String(stock.name || symbol).trim()
  const industry = String(stock.industry || stock.category || '觀察中').trim()
  const price = String(stock.price || '-').trim()
  const change = String(stock.changePercent || stock.change || '0.0%').trim()

  return {
    category: stock.category || industry,
    symbol,
    name,
    price,
    change,
    signal: stock.signal || `${industry} 觀察中`,
    trigger: stock.trigger || `留意 ${symbol} 是否延續量價結構`,
    thesis: stock.thesis || `${name} 屬於 ${industry} 類別，可先放入自選股持續追蹤產業節奏與價格位置。`,
  }
}

export function loadStoredWatchlistStocks() {
  if (!canUseStorage()) return []

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    const parsed = raw ? JSON.parse(raw) : []
    return Array.isArray(parsed)
      ? parsed.map(normalizeWatchlistStock).filter((item) => item.symbol)
      : []
  } catch {
    return []
  }
}

function saveStoredWatchlistStocks(stocks) {
  if (!canUseStorage()) return
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(stocks))
}

export function addWatchlistStock(stock) {
  const candidate = normalizeWatchlistStock(stock)
  const current = loadStoredWatchlistStocks()

  if (!candidate.symbol) {
    return { added: false, reason: 'missing-symbol', stock: null }
  }

  if (current.some((item) => item.symbol === candidate.symbol)) {
    return { added: false, reason: 'duplicate', stock: candidate }
  }

  const next = [...current, candidate]
  saveStoredWatchlistStocks(next)
  return { added: true, reason: 'added', stock: candidate }
}

export function mergeWatchlistStocks(baseStocks = []) {
  const merged = new Map()

  for (const item of [...baseStocks, ...loadStoredWatchlistStocks()]) {
    const normalized = normalizeWatchlistStock(item)
    if (normalized.symbol) merged.set(normalized.symbol, normalized)
  }

  return [...merged.values()]
}
