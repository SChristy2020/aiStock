export const fallbackSectors = [
  { name: '半導體', change: 1.8, volume: '+18%', hotStocks: ['2330', '2454'], note: '晶圓代工、IC 設計與先進封裝同步受資金關注，短線觀察權值股帶動性。', stockCount: 48 },
  { name: 'AI 伺服器', change: 2.4, volume: '+31%', hotStocks: ['2382', '6669'], note: '伺服器、散熱、電源與機殼供應鏈維持高討論度，量能是否延續是關鍵。', stockCount: 22 },
  { name: '電子零組件', change: 1.1, volume: '+12%', hotStocks: ['2308', '2327'], note: '被動元件與連接器受惠高速傳輸需求，留意族群輪動速度。', stockCount: 55 },
  { name: '金融', change: -0.2, volume: '-4%', hotStocks: ['2881', '2882'], note: '金融股偏防禦，資金在高息與壽險題材間切換。', stockCount: 30 },
  { name: '航運', change: 0.6, volume: '+9%', hotStocks: ['2603', '2615'], note: '運價題材支撐反彈，但波動仍受國際報價與景氣循環牽動。', stockCount: 18 },
  { name: '綠能', change: 1.0, volume: '+14%', hotStocks: ['1609', '6443'], note: '電力設備與儲能題材延續，資金開始往次族群擴散。', stockCount: 17 },
]

export const fallbackTopics = [
  {
    name: 'AI 伺服器',
    change: 2.6,
    heat: 96,
    turnover: 38,
    sectors: ['AI 伺服器', '電子零組件', '半導體'],
    symbols: ['2382', '6669', '3017'],
    note: 'AI 訂單與供應鏈擴產消息持續帶動市場關注，資金延續性高。',
  },
  {
    name: '先進封裝',
    change: 1.7,
    heat: 88,
    turnover: 22,
    sectors: ['半導體', '電子零組件'],
    symbols: ['2330', '3711', '3189'],
    note: 'CoWoS 與先進製程需求延續，設備與材料股同步受惠。',
  },
  {
    name: '散熱模組',
    change: 1.3,
    heat: 82,
    turnover: 17,
    sectors: ['AI 伺服器', '電子零組件'],
    symbols: ['3017', '3324', '3653'],
    note: '高功耗運算推升散熱規格升級，題材仍有擴散空間。',
  },
  {
    name: '電力設備',
    change: 1.1,
    heat: 76,
    turnover: 13,
    sectors: ['綠能'],
    symbols: ['1609', '1519', '6443'],
    note: '重電、電網與儲能題材延續，市場觀察政策與接單動能。',
  },
  {
    name: '高股息 ETF',
    change: -0.3,
    heat: 68,
    turnover: 14,
    sectors: ['金融'],
    symbols: ['2881', '2882', '2891'],
    note: '資金偏防守時容易回流，但短線缺少明顯攻擊性。',
  },
]

export const fallbackRelatedNews = [
  { title: '電子權值震盪，但資金仍集中在 AI 與半導體主軸', source: '市場整理', time: '06/07 13:30' },
  { title: '重電與電力設備題材延續，資金尋找電子外擴散方向', source: '政策觀察', time: '06/07 11:10' },
  { title: '高位股波動放大，市場更重視成交量是否同步放大', source: '盤勢觀察', time: '06/07 09:45' },
]

export function formatPercent(value, digits = 1) {
  const number = Number(value) || 0
  return `${number >= 0 ? '+' : ''}${number.toFixed(digits)}%`
}

export function parseSignedNumber(value) {
  const matched = String(value ?? '').replace(/[^0-9+\-.]/g, '')
  return Number(matched) || 0
}

export function clamp(value, min = 8, max = 100) {
  return Math.min(Math.max(value, min), max)
}

export function normalizeSectors(value) {
  return Array.isArray(value) && value.length ? value : fallbackSectors
}

export function normalizeTopics(value, sectors = fallbackSectors) {
  if (Array.isArray(value) && value.length && typeof value[0] === 'object') {
    return value
  }
  if (Array.isArray(value) && value.length) {
    return value.map((name, index) => {
      const sector = sectors[index % sectors.length] || sectors[0]
      return {
        name,
        change: Number((sector?.change || 0) + 0.2 - index * 0.18).toFixed(1),
        heat: clamp(90 - index * 6, 52, 98),
        turnover: clamp(28 - index * 3, 8, 40),
        sectors: [sector?.name].filter(Boolean),
        symbols: sector?.hotStocks || [],
        note: `${name} 目前與 ${sector?.name || '市場主流族群'} 連動度較高，適合搭配量能與代表股強弱一起看。`,
      }
    })
  }
  return fallbackTopics
}

export function buildTopicDetail(topic, sectors) {
  const matchedSectors = sectors.filter((sector) => topic.sectors?.includes(sector.name))
  const baseChange = Number(topic.change) || 0
  return {
    name: topic.name,
    change: baseChange,
    heat: topic.heat ?? clamp(72 + baseChange * 10, 30, 98),
    turnover: topic.turnover ?? clamp(16 + baseChange * 4, 8, 40),
    note: topic.note,
    sectors: matchedSectors,
    symbols: topic.symbols || matchedSectors.flatMap((sector) => sector.hotStocks || []).slice(0, 4),
  }
}
