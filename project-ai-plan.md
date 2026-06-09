# aiStock AI 應用架構規劃

> 本文件聚焦 `aiStock` 的 AI 應用架構、資料流、後端分層、MVP 範圍與後續擴充策略。  
> 原始產品頁面與 UX 規劃可參考 `project-plan.md`。

---

## 1. AI 產品定位

`aiStock` 的 AI 定位不是取代專業券商看盤軟體，也不是直接給買賣訊號，而是：

> **以 AI Chat 為核心的台股分析助手，透過結構化資料幫助使用者快速理解市場、個股、類股、新聞與自選股狀態。**

核心方向：

```text
AI 對話為核心
行情、財務、籌碼、新聞、自選股為資料支撐層
```

使用者主要需求：

```text
我想問 AI：
- 今天市場到底發生什麼事？
- 這檔股票目前狀況如何？
- 這個類股為什麼強或弱？
- 我的自選股今天有什麼異常？
- 這則新聞可能影響哪些股票？
```

---

## 2. AI 應用核心架構

目前 `aiStock` 第一版適合採用：

> **Structured Data-Driven AI Stock Analysis Assistant**  
> **結構化資料驅動的 AI 股票分析助手**

也就是 AI 不直接憑模型記憶回答，而是依賴站內資料與外部資料源整理後的結果。

```text
使用者問題
   ↓
頁面上下文 Context
   ↓
AI Orchestration Layer
   ↓
站內結構化資料
   ↓
Prompt Template
   ↓
LLM 生成回答
   ↓
結構化 AI 分析結果
```

### 架構圖

```text
Frontend Pages
├─ Dashboard
├─ AI Chat
├─ Stock Detail
├─ Sector / Topic
├─ Watchlist
├─ News / Insights
└─ Settings
        ↓
Page Context
├─ currentStock
├─ currentSector
├─ currentTopic
├─ currentNews
├─ watchlist
├─ userPreferences
└─ recentConversation
        ↓
AI Orchestration Layer
├─ Intent Router
├─ Context Builder
├─ Prompt Composer
└─ LLM Response Generator
        ↓
Data Layer
├─ MarketData
├─ StockProfile
├─ FinancialData
├─ ChipData
├─ NewsData
└─ UserData
        ↓
AI Response
├─ 結論
├─ 資料時間
├─ 資料來源
├─ 分析內容
├─ 風險提醒
└─ 可追蹤重點
```

---

## 3. AI 不是資料真相來源

AI 在本專案中的角色是：

```text
AI = 解讀層 / 回答層 / 整理層
資料庫與資料 API = 真相來源
```

因此所有金融分析回答都應遵守：

- 不讓 LLM 憑空生成行情數字。
- 不讓 LLM 自行猜測財務數據。
- 不讓 LLM 直接給絕對買賣建議。
- 每次回答都要標示資料時間。
- 有使用行情、財報、新聞時，應標示資料來源。
- 回答應包含風險提醒與免責說明。

建議固定顯示：

```text
資料時間：YYYY-MM-DD HH:mm
此內容為資訊整理與分析輔助，非買賣建議。
```

---

## 4. AI Orchestration Layer 後端分層

第一版後端不需要做完整 Agent，可以先做固定流程：

```text
Intent Router → Context Builder → Prompt Composer → LLM Response Generator
```

### 4.1 Intent Router

負責判斷使用者問題類型。

MVP 可先支援以下 intent：

```text
stock_analysis      個股分析
market_summary      大盤分析
sector_analysis     類股分析
topic_analysis      題材分析
news_summary        新聞摘要
watchlist_review    自選股追蹤
risk_check          風險檢查
general_question    一般問題
```

範例：

```text
「幫我分析 2330 台積電」
→ stock_analysis

「今天半導體為什麼強？」
→ sector_analysis

「我的自選股今天有什麼異常？」
→ watchlist_review
```

---

### 4.2 Context Builder

負責依照 intent 組裝 AI 需要的資料。

資料來源可能包含：

```text
目前頁面上下文
股票基本資料
個股行情
財務資料
籌碼資料
新聞摘要
類股資料
自選股資料
使用者偏好
最近對話摘要
```

範例：

```text
使用者在 /stocks/2330 問：
「這檔最近狀況如何？」

Context Builder 應組裝：
- currentStock: 2330
- stockProfile
- latestQuote
- recentFinancials
- chipData
- relatedNews
- sameSectorComparison
- userWatchlistStatus
```

---

### 4.3 Prompt Composer

負責根據 intent 套用固定回答模板。

例如個股分析模板：

```text
請根據以下資料分析這檔股票。
回答請包含：
1. 結論
2. 目前股價狀態
3. 基本面觀察
4. 技術面觀察
5. 籌碼面觀察
6. 近期新聞影響
7. 風險提醒
8. 可追蹤重點

限制：
- 不要給絕對買賣建議
- 不要使用未提供的數字
- 必須標示資料時間
- 必須提醒此內容非投資建議
```

---

### 4.4 LLM Response Generator

負責將整理好的 context 轉成自然語言回答。

輸入：

```text
userQuestion
intent
context
promptTemplate
responseRules
```

輸出：

```text
structuredAnswer
stockCards
charts
followUpQuestions
sourceReferences
disclaimer
```

---

## 5. AI 功能模組

第一版 AI 功能可分成 5 大類。

### 5.1 個股分析

使用情境：

```text
幫我分析 2330 台積電
台積電最近是利多還是利空？
這檔股票今天為什麼漲？
```

需要資料：

```text
StockProfile
MarketData
FinancialData
ChipData
NewsData
SectorData
```

回答重點：

```text
結論
目前股價狀態
基本面觀察
技術面觀察
籌碼面觀察
新聞影響
風險提醒
可追蹤重點
```

---

### 5.2 類股 / 題材分析

使用情境：

```text
今天半導體為什麼強？
AI 概念股裡誰最抗跌？
金融股現在適合追蹤嗎？
```

需要資料：

```text
SectorData
TopicData
MarketData
CapitalFlowData
RelatedStocks
RelatedNews
```

回答重點：

```text
類股目前偏強 / 偏弱 / 震盪
今日表現
資金流向
強弱成分股
題材與新聞
風險提醒
可追蹤股票
```

---

### 5.3 新聞摘要與影響分析

使用情境：

```text
最近台積電有哪些重要新聞？
這則新聞會影響哪些股票？
AI 伺服器新聞對台股有什麼影響？
```

需要資料：

```text
NewsData
RelatedStocks
RelatedSectors
HistoricalPriceReaction
TopicData
```

回答重點：

```text
新聞摘要
關聯股票
可能影響類股
短線題材或基本面變化
市場是否可能已反映
風險提醒
```

---

### 5.4 自選股追蹤

使用情境：

```text
我的自選股今天有什麼異常？
我的持股是不是太集中在半導體？
今天有哪些自選股值得注意？
```

需要資料：

```text
UserWatchlist
MarketData
NewsData
ChipData
UserPreferences
```

回答重點：

```text
今日總結
異常股票
漲跌幅異常
成交量異常
新聞異常
籌碼異常
產業集中度
值得追蹤標的
```

---

### 5.5 投資風險提醒

使用情境：

```text
這幾檔股票是不是太集中在同一產業？
我的自選股風險高嗎？
這檔股票目前有哪些風險？
```

需要資料：

```text
StockProfile
UserWatchlist
SectorData
VolatilityData
FinancialData
NewsData
```

回答重點：

```text
產業集中風險
股價波動風險
籌碼轉弱風險
財報不如預期風險
題材退燒風險
國際市場連動風險
```

---

## 6. 資料層設計

MVP 階段不需要完整金融資料庫，但需要先建立乾淨的資料結構。

```text
Data Layer
├─ MarketData
├─ StockProfile
├─ FinancialData
├─ ChipData
├─ NewsData
├─ SectorData
├─ TopicData
└─ UserData
```

### 6.1 MarketData

```text
大盤指數
個股行情
類股行情
成交量
成交金額
漲跌幅
開高低收
交易狀態
資料時間
```

### 6.2 StockProfile

```text
股票代號
股票名稱
公司全名
市場別
產業別
主要業務
股本
成立日期
上市日期
官方網站
公司地址
```

### 6.3 FinancialData

```text
月營收
EPS
本益比
殖利率
毛利率
營益率
淨利率
營收年增率
營收月增率
```

### 6.4 ChipData

```text
外資買賣超
投信買賣超
自營商買賣超
三大法人合計
融資
融券
券資比
```

### 6.5 NewsData

```text
新聞標題
新聞來源
發布時間
新聞摘要
關聯股票
關聯類股
關聯題材
新聞重要性
```

### 6.6 UserData

```text
使用者
自選股
股票分組
投資偏好
AI 回答偏好
提醒設定
對話紀錄
對話摘要
```

---

## 7. 建議資料庫資料表

MVP 可先用 MySQL 或 PostgreSQL。

```text
users
user_preferences
watchlists
watchlist_items
stock_profiles
market_quotes
financial_metrics
chip_trading
news_items
news_stock_relations
chat_sessions
chat_messages
memory_summaries
```

### AI 相關資料表

```text
chat_sessions
├─ id
├─ user_id
├─ title
├─ context_type
├─ context_ref
├─ created_at
└─ updated_at

chat_messages
├─ id
├─ session_id
├─ role
├─ content
├─ intent
├─ context_snapshot
├─ sources
├─ created_at
└─ updated_at

memory_summaries
├─ id
├─ user_id
├─ summary_type
├─ summary
├─ related_symbols
├─ created_at
└─ updated_at
```

---

## 8. 頁面與 AI 上下文關係

每個頁面都應能將目前上下文交給 AI Chat。

```text
Dashboard
└─ 帶入今日大盤、熱門類股、排行榜、自選股概況

Stock Detail
└─ 帶入目前股票代號、行情、基本面、籌碼面、技術面、新聞

Sector / Topic
└─ 帶入類股 / 題材入口、板塊圖、排行與市場篩選條件

Sector Detail
└─ 帶入目前類股、成分股、資金流向、相關新聞

Topic Detail
└─ 帶入目前題材、受惠族群、代表股、相關新聞

Watchlist
└─ 帶入使用者自選股、分組、今日異常、投資偏好

News / Insights
└─ 帶入新聞內容、關聯股票、類股影響

Settings
└─ 帶入投資偏好、AI 回答偏好、提醒規則
```

---

## 9. AI Chat 工作台設計

AI Chat 是整個網站的核心，建議做成「股票分析工作台」。

```text
AI Chat
├─ 全站 Sidebar
├─ AI Chat 輔助面板
│  ├─ 對話紀錄
│  ├─ 分析分類
│  └─ 最近查詢
├─ AI 對話主區
│  ├─ 使用者問題
│  ├─ AI 回答
│  ├─ 股票卡片
│  ├─ 資料來源
│  └─ 後續追問建議
└─ 右側股票資訊面板
   ├─ 目前分析股票
   ├─ 即時 / 延遲行情
   ├─ 主要指標
   ├─ 近期新聞
   └─ 加入自選股
```

手機版建議：

```text
左上 menu：全站 Sidebar
Chat 頂部按鈕：對話紀錄 / 分析分類
右上按鈕：目前股票資訊
中間主畫面：AI 對話與輸入框
```

---

## 10. AI 回答格式

### 10.1 個股分析模板

```text
資料時間：YYYY-MM-DD HH:mm
此內容為資訊整理與分析輔助，非買賣建議。

結論
- 用 2 到 3 句話說明目前狀態。

目前股價狀態
- 股價位置
- 漲跌幅
- 成交量變化

基本面觀察
- 營收
- EPS
- 毛利率
- 本益比
- 殖利率

技術面觀察
- 均線位置
- RSI
- MACD
- 量價關係

籌碼面觀察
- 外資
- 投信
- 自營商
- 融資融券

近期新聞影響
- 重要新聞摘要
- 對股價或產業的可能影響

風險提醒
- 產業風險
- 股價過熱風險
- 籌碼轉弱風險
- 財報或營收不如預期風險

可追蹤重點
- 接下來要看哪些資料
- 哪些價格或指標值得注意
```

---

### 10.2 類股分析模板

```text
資料時間：YYYY-MM-DD HH:mm
此內容為資訊整理與分析輔助，非買賣建議。

結論
- 這個類股目前偏強、偏弱或震盪。

今日表現
- 類股漲跌幅
- 成交量變化
- 強勢 / 弱勢成分股

資金流向
- 是否有資金明顯流入
- 是否集中在少數龍頭股

題材與新聞
- 近期主要題材
- 新聞是否有延續性

族群內比較
- 強勢股
- 落後補漲股
- 風險較高股票

風險提醒
- 是否短線漲多
- 是否題材退燒
- 是否受國際市場影響

可追蹤重點
- 後續觀察指標
- 重要個股
```

---

### 10.3 自選股追蹤模板

```text
資料時間：YYYY-MM-DD HH:mm
此內容為資訊整理與分析輔助，非買賣建議。

今日總結
- 我的自選股今天整體偏強、偏弱或分歧。

異常股票
- 漲跌幅異常
- 成交量異常
- 新聞異常
- 籌碼異常

分散風險
- 是否集中在同一產業
- 是否集中在高波動股票
- 是否缺少防禦型標的

值得追蹤
- 今日最值得追蹤的股票
- 原因
- 後續觀察重點
```

---

## 11. 輕量記憶策略

第一版不需要完整長期記憶，先做輕量記憶即可。

### 11.1 Session 層記憶

```text
保存完整對話紀錄
保存目前分析上下文
保存最近幾輪問答
```

適用：

```text
同一輪對話中，使用者說：
「那它跟聯發科比呢？」
系統能知道「它」指的是上一輪的台積電。
```

### 11.2 User 層記憶

```text
最近查過的股票
最近查過的類股
使用者自選股
使用者投資偏好
AI 回答偏好
壓縮後的對話摘要
```

原則：

```text
每次 prompt 只注入必要摘要
避免把完整歷史對話全部塞進 prompt
避免 token 過大
```

---

## 12. RAG / 向量資料庫 / MCP 取捨

### 12.1 MVP 不建議優先導入

第一版不建議把以下技術當作核心基礎設施：

```text
向量資料庫
完整 RAG 系統
MCP 工具平台
完整 Agent Workflow
Fine-tuning
```

原因：

```text
MVP 主要資料是行情、財務、籌碼、自選股與新聞摘要
這些大多可以用結構化資料處理
一開始導入 RAG / Agent 會提高複雜度
不一定直接提升產品可用性
```

---

### 12.2 後續適合導入 RAG 的情境

```text
大量新聞全文檢索
財報 PDF 檢索
法說會逐字稿檢索
研究報告檢索
歷史公告檢索
使用者長期對話語意搜尋
```

後續架構可擴充為：

```text
Structured Data
        +
Vector Search / RAG
        +
LLM Response Generator
```

---

### 12.3 後續適合導入 MCP / Agent 的情境

```text
需要整合多個外部工具
需要讓 AI 自動查詢不同 API
需要產生每日報告
需要自動監控異常並通知
需要跨工具完成工作流
```

例如：

```text
每日 08:30 自動整理自選股摘要
盤中監控股票異常波動
新聞出現重大事件時自動找關聯股票
使用者問複雜問題時自動拆解成多步查詢
```

---

## 13. MVP AI 開發優先順序

### Phase 1：MVP

```text
1. 建立整體路由與版面
2. 完成 Dashboard 靜態版
3. 完成 AI Chat 版面
4. 建立股票搜尋 Command Palette
5. 建立股票卡片
6. 建立 Stock Detail 基本資料
7. 將 Stock Detail 股票上下文帶入 Chat
8. 建立 Watchlist 基本功能
9. 將 Watchlist 上下文帶入 Chat
10. 完成 AI 個股分析基本回答
11. 補上資料時間與免責提示
```

Phase 1 成功標準：

```text
使用者可以搜尋股票
使用者可以進入股票詳情
使用者可以問 AI 股票問題
AI 可以根據站內資料產生基本分析
使用者可以建立簡單自選股
```

---

### Phase 2：分析強化

```text
K 線圖
技術指標
籌碼資料
新聞摘要
類股頁
AI 類股解讀
自選股 AI 摘要
```

Phase 2 成功標準：

```text
AI 可以整合基本面、籌碼面、技術面與新聞
使用者可以從類股 / 題材找到可追蹤股票
自選股可以產生每日摘要
```

---

### Phase 3：個人化

```text
投資偏好設定
追蹤提醒
每日 AI 報告
風險分散檢查
對話記憶
個人化推薦觀察清單
```

Phase 3 成功標準：

```text
AI 回答能根據使用者偏好調整
Watchlist 成為每日回訪入口
系統能主動提醒股票、新聞與風險異常
```

---

## 14. MVP 可以暫緩的功能

第一版可以先不做：

```text
完整 RAG
向量資料庫
完整 Agent
Fine-tuning
回測功能
交易下單功能
完整投資組合損益計算
進階條件選股
社群功能
過於複雜的技術指標
```

原因：

```text
這些功能會增加系統複雜度
但不一定能立即驗證核心價值
MVP 目標應該先驗證：使用者是否願意用 AI 問股票與市場
```

---

## 15. API 設計草案

### 15.1 AI Chat API

```text
POST /api/ai/chat
```

Request：

```json
{
  "sessionId": "session_001",
  "message": "幫我分析 2330 台積電",
  "pageContext": {
    "page": "stock-detail",
    "symbol": "2330"
  }
}
```

Response：

```json
{
  "intent": "stock_analysis",
  "answer": "...",
  "dataTime": "2026-06-08 13:30",
  "sources": [
    "market_quotes",
    "stock_profiles",
    "financial_metrics",
    "news_items"
  ],
  "cards": [
    {
      "type": "stock",
      "symbol": "2330",
      "name": "台積電"
    }
  ],
  "followUpQuestions": [
    "要不要比較台積電和聯發科？",
    "要不要查看近期新聞影響？"
  ],
  "disclaimer": "此內容為資訊整理與分析輔助，非買賣建議。"
}
```

---

### 15.2 Stock Context API

```text
GET /api/stocks/:symbol/context
```

用途：提供 AI 分析股票時需要的完整上下文。

Response：

```json
{
  "symbol": "2330",
  "profile": {},
  "quote": {},
  "financials": {},
  "chips": {},
  "news": [],
  "sector": {},
  "dataTime": "2026-06-08 13:30"
}
```

---

### 15.3 Watchlist Context API

```text
GET /api/users/me/watchlist/context
```

用途：提供 AI 分析自選股時需要的上下文。

Response：

```json
{
  "watchlists": [],
  "items": [],
  "summary": {},
  "alerts": [],
  "userPreferences": {},
  "dataTime": "2026-06-08 13:30"
}
```

---

## 16. 前端狀態設計建議

AI Chat 需要知道目前頁面上下文，建議建立一個全站共用的 AI context store。

```text
aiContextStore
├─ currentPage
├─ currentStock
├─ currentSector
├─ currentTopic
├─ currentNews
├─ selectedWatchlist
├─ userPreferences
└─ recentPrompt
```

可能操作：

```text
setCurrentStock(symbol)
setCurrentSector(sectorName)
setCurrentTopic(topicName)
setCurrentNews(newsId)
openAIChatWithContext(context)
clearAIContext()
```

使用情境：

```text
使用者在 Stock Detail 點擊「AI 分析這檔股票」
→ setCurrentStock('2330')
→ openAIChatWithContext({ type: 'stock', symbol: '2330' })
→ AI Chat 自動帶入股票上下文
```

---

## 17. AI 回答安全與品質規則

AI 回答必須遵守：

```text
不可保證獲利
不可說一定買 / 一定賣
不可假裝有即時資料
不可使用未提供的數字
不可省略資料時間
不可省略風險提醒
不可把新聞影響說成確定結果
```

建議回答語氣：

```text
可以觀察
可能代表
需要留意
偏向
目前資料顯示
若後續出現 ... 則需要重新評估
```

避免回答語氣：

```text
一定會漲
一定會跌
現在必買
保證獲利
明天會漲停
```

---

## 18. 開發檢查清單

### AI 架構檢查

```text
[ ] 是否有 Intent Router
[ ] 是否有 Context Builder
[ ] 是否有 Prompt Composer
[ ] 是否有 LLM Response Generator
[ ] 是否有資料時間欄位
[ ] 是否有資料來源欄位
[ ] 是否有免責提示
[ ] 是否有錯誤處理
```

### 資料檢查

```text
[ ] 股票代號可以正確查詢
[ ] 股票基本資料完整
[ ] 行情資料有資料時間
[ ] 財務資料有期間標記
[ ] 籌碼資料有日期
[ ] 新聞資料有來源與時間
[ ] 自選股資料可帶入 AI
```

### 前端檢查

```text
[ ] Dashboard 可以開啟 AI Chat
[ ] Stock Detail 可以帶股票進入 AI Chat
[ ] Watchlist 可以帶自選股進入 AI Chat
[ ] News 可以帶新聞進入 AI Chat
[ ] AI 回答可以顯示股票卡片
[ ] AI 回答可以顯示資料來源
[ ] 手機版側欄可以收合
```

---

## 19. 建議實作順序

最推薦的落地順序：

```text
1. 先完成資料模型與假資料
2. 建立股票搜尋 Command Palette
3. 建立 Stock Detail 基本頁
4. 建立 AI Chat UI
5. 完成 Intent Router
6. 完成 Stock Context Builder
7. 完成個股分析 Prompt Template
8. 串接 LLM API
9. 加上資料時間與免責提示
10. 建立 Watchlist
11. 將 Watchlist 上下文接進 AI
12. 擴充類股與新聞分析
```

---


## 20. 目前開發項目與執行步驟

本節將前面的 AI 架構規劃整理成「現在可以直接開始做」的開發項目。核心原則是先完成 MVP，不要太早投入 RAG、完整 Agent、MCP、Fine-tuning 或複雜投資組合功能。

### 20.1 Step 1：建立專案基礎架構

先把網站主要頁面與路由架起來，讓整體產品骨架可以運作。

```text
[ ] 建立整體 route
[ ] 建立全站 Layout
[ ] 建立 Sidebar
[ ] 建立 Dashboard 頁
[ ] 建立 AI Chat 頁
[ ] 建立 Stock Detail 頁
[ ] 建立 Watchlist 頁
```

此階段不需要把每個頁面做完整，重點是先讓頁面可以切換，並確認 Sidebar、Layout、Route 架構清楚。

---

### 20.2 Step 2：建立資料模型與假資料

因為 `aiStock` 的 AI 是依賴結構化資料回答，所以必須先準備資料模型與 mock data。

```text
[x] stock_profiles 股票基本資料
[x] market_quotes 股票行情
[x] financial_metrics 財務指標
[x] chip_trading 籌碼資料
[x] news_items 新聞資料
[x] watchlists 自選股
[x] user_preferences 使用者偏好
```

MVP 可以先使用假資料或固定 JSON，不一定要馬上串接真實 API。重點是讓 AI Context Builder 有穩定的資料格式可以使用。

---

### 20.3 Step 3：建立股票搜尋 Command Palette

股票搜尋是使用者進入股票分析流程的主要入口。

```text
[x] 建立全站股票搜尋元件
[x] 支援股票代號搜尋，例如 2330
[x] 支援股票名稱搜尋，例如 台積電
[x] 搜尋結果顯示股票代號、名稱、產業、價格
[x] 點擊搜尋結果後跳轉到 /stocks/:symbol
[x] 支援加入自選股
[x] 支援 AI 分析入口
```

完成後，使用者應該可以從 Dashboard、Sidebar、AI Chat 或 Stock Detail 頁面快速找到股票。

---

### 20.4 Step 4：建立 Stock Detail 基本頁

股票詳情頁第一版先做成「投資儀表板」，不要一開始做成複雜的完整金融終端。

```text
[x] 顯示股票代號
[x] 顯示股票名稱
[x] 顯示公司全名
[x] 顯示市場別
[x] 顯示產業別
[x] 顯示最新價
[x] 顯示漲跌幅
[x] 顯示成交量
[x] 顯示開盤、最高、最低、昨收
[x] 顯示資料時間
[x] 加入「AI 分析這檔股票」按鈕
[x] 加入「加入自選股」按鈕
```

此頁 MVP 先完成「概覽」即可，財務、籌碼、技術、新聞可以先以摘要或假資料呈現。

---

### 20.5 Step 5：建立 AI Chat UI

AI Chat 是整個產品核心，需要先完成基本互動畫面。

```text
[x] 建立 AI 對話主區
[x] 建立使用者輸入框
[x] 建立 AI 回答區塊
[x] 建立對話紀錄區
[x] 建立右側股票資訊面板
[x] 支援股票卡片顯示
[x] 支援資料來源顯示
[x] 支援後續追問建議
```

MVP 重點不是視覺華麗，而是要能完成：使用者輸入問題、AI 回答、顯示股票資訊、標示資料時間與資料來源。

---

### 20.6 Step 6：建立全站 AI Context Store

AI Context Store 是讓各頁面可以把目前上下文帶入 AI Chat 的關鍵。

建議狀態欄位：

```text
[x] currentPage
[x] currentStock
[x] currentSector
[x] currentTopic
[x] currentNews
[x] selectedWatchlist
[x] userPreferences
[x] recentPrompt
```

建議操作方法：

```text
[x] setCurrentStock(symbol)
[x] setCurrentSector(sectorName)
[x] setCurrentNews(newsId)
[x] openAIChatWithContext(context)
[x] clearAIContext()
```

使用範例：

```text
使用者在台積電頁點擊「AI 分析」
   ↓
setCurrentStock('2330')
   ↓
openAIChatWithContext({ type: 'stock', symbol: '2330' })
```

---

### 20.7 Step 7：建立 AI Chat API

先規劃一支主要 API，作為所有 AI 問答的核心入口。

```text
POST /api/ai/chat
```

Request 建議包含：

```text
[x] sessionId
[x] message
[x] pageContext
[x] symbol
[x] userId
```

Response 建議包含：

```text
[x] intent
[x] answer
[x] dataTime
[x] sources
[x] cards
[x] followUpQuestions
[x] disclaimer
```

這支 API 後續會串接 Intent Router、Context Builder、Prompt Composer 與 LLM Response Generator。

---

### 20.8 Step 8：建立 Intent Router

Intent Router 負責判斷使用者問題屬於哪一種分析類型。

MVP 先支援：

```text
[x] stock_analysis 個股分析
[x] market_summary 大盤分析
[x] sector_analysis 類股分析
[x] news_summary 新聞摘要
[x] watchlist_review 自選股追蹤
[x] risk_check 風險檢查
[x] general_question 一般問題
```

判斷範例：

```text
幫我分析 2330 台積電
→ stock_analysis

今天半導體為什麼強？
→ sector_analysis

我的自選股有什麼風險？
→ watchlist_review
```

MVP 階段可以先用 rule-based 判斷，例如關鍵字、股票代號格式、目前頁面上下文，不一定要一開始就用 LLM 做分類。

---

### 20.9 Step 9：建立 Stock Context Builder

Stock Context Builder 是 AI 回答個股問題最重要的資料組裝層。

```text
[x] 根據 symbol 取得股票基本資料
[x] 取得最新行情
[x] 取得財務資料
[x] 取得籌碼資料
[x] 取得相關新聞
[x] 取得同類股資料
[x] 取得使用者是否已加入自選股
[x] 組成 stockContext
```

API 範例：

```text
GET /api/stocks/:symbol/context
```

回傳內容建議包含：

```text
profile
quote
financials
chips
news
sector
dataTime
sources
```

---

### 20.10 Step 10：建立個股分析 Prompt Template

第一版先完成最重要的模板：個股分析。

回答結構：

```text
[x] 結論
[x] 目前股價狀態
[x] 基本面觀察
[x] 技術面觀察
[x] 籌碼面觀察
[x] 近期新聞影響
[x] 風險提醒
[x] 可追蹤重點
```

Prompt 限制：

```text
[x] 不給絕對買賣建議
[x] 不使用未提供的數字
[x] 必須標示資料時間
[x] 必須顯示非投資建議
[x] 必須列出資料來源
```

這個模板會直接影響 AI 回答品質，建議優先做好。

---

### 20.11 Step 11：串接 LLM API

等資料與 Prompt 結構都準備好，再串接 LLM API。

```text
[x] 將 userQuestion 傳入
[x] 將 intent 傳入
[x] 將 context 傳入
[x] 將 promptTemplate 傳入
[x] 取得 AI 回答
[x] 回傳給前端顯示
```

注意事項：

```text
[x] 不讓 AI 自己編數字
[x] 不讓 AI 假裝有即時資料
[x] 不讓 AI 直接說買進或賣出
[x] 回答失敗時要有 fallback 訊息
[x] Context 不完整時要明確說明資料不足
```

建議配置（MVP）：

```text
AI_PROVIDER=openai
AI_FALLBACK_MODE=message
OPENAI_API_KEY=你的金鑰
OPENAI_MODEL=gpt-4.1-mini
OPENAI_BASE_URL=https://api.openai.com/v1/responses
OPENAI_TIMEOUT_SECONDS=30
OPENAI_MAX_OUTPUT_TOKENS=1200
OPENAI_TEMPERATURE=0.2
```

目前串接策略：

```text
[x] Provider 預設使用 OpenAI Responses API
[x] 若未設定 OPENAI_API_KEY 或外部呼叫失敗，回傳保守 fallback 訊息
[x] Prompt 使用 stock context、intent、question 與 guardrails
[x] LLM 回傳格式固定為 answer / sections / follow_ups JSON
[x] 回應仍保留 dataTime / sources / disclaimer 給前端顯示
```

---

### 20.12 Step 12：加上資料時間、資料來源、免責提示

金融 AI 產品一定要顯示資料時間與風險說明。

```text
[ ] 每次回答顯示資料時間
[ ] 每次回答顯示資料來源
[ ] 每次回答顯示免責提示
[ ] 每次回答包含風險提醒
```

固定文案可先使用：

```text
資料時間：YYYY-MM-DD HH:mm
此內容為資訊整理與分析輔助，非買賣建議。
```

---

### 20.13 Step 13：建立 Chat Session 與 Message 紀錄

讓使用者可以查看歷史對話，也方便後續做輕量記憶。

```text
[ ] chat_sessions
[ ] chat_messages
[ ] 儲存 user message
[ ] 儲存 assistant answer
[ ] 儲存 intent
[ ] 儲存 context_snapshot
[ ] 儲存 sources
```

建議資料表：

```text
chat_sessions
chat_messages
memory_summaries
```

---

### 20.14 Step 14：建立 Watchlist 基本功能

自選股是後續個人化 AI 的基礎。

```text
[ ] 新增自選股
[ ] 刪除自選股
[ ] 顯示自選股列表
[ ] 顯示股價
[ ] 顯示漲跌幅
[ ] 顯示成交量
[ ] 顯示今日簡評
```

第一版不用做完整投資組合，也不用計算損益，先做到追蹤股票即可。

---

### 20.15 Step 15：把 Watchlist 接進 AI

讓使用者可以直接問自己的自選股狀態。

使用者問題範例：

```text
我的自選股今天有什麼異常？
我的股票是不是太集中在半導體？
今天哪幾檔最值得注意？
```

需要建立：

```text
[ ] GET /api/users/me/watchlist/context
[ ] 組裝自選股行情
[ ] 組裝自選股新聞
[ ] 組裝產業分布
[ ] 組裝使用者偏好
[ ] 建立 watchlist_review prompt
```

---

### 20.16 Step 16：建立 Dashboard 基本首頁

Dashboard 先做「市場總覽 + AI 入口」。

```text
[ ] 搜尋 / AI 問答入口
[ ] 今日大盤摘要
[ ] 加權指數
[ ] 櫃買指數
[ ] 成交量
[ ] 漲跌家數
[ ] 強勢類股
[ ] 弱勢類股
[ ] 漲幅榜
[ ] 跌幅榜
[ ] 熱門新聞摘要
[ ] AI 精選觀察
[ ] 自選股預覽
```

首頁重點不是一次塞滿功能，而是讓使用者一進站就能快速理解市場，並自然進入 AI 對話。

---

### 20.17 目前最推薦的開發順序

若以 MVP 落地為目標，建議依照以下順序開發：

```text
1. 建立資料模型與 mock data
2. 建立網站 route 與 layout
3. 建立股票搜尋 Command Palette
4. 建立 Stock Detail 基本頁
5. 建立 AI Chat UI
6. 建立 aiContextStore
7. 建立 /api/ai/chat
8. 建立 Intent Router
9. 建立 Stock Context Builder
10. 建立個股分析 Prompt Template
11. 串接 LLM API
12. 顯示資料時間、來源、免責提示
13. 建立 Chat 對話紀錄
14. 建立 Watchlist 基本功能
15. 將 Watchlist 上下文接進 AI
16. 再做 Dashboard、類股、新聞分析
```

---

### 20.18 現階段先不要做的項目

以下功能先放到後期，避免 MVP 範圍過大：

```text
[ ] RAG
[ ] 向量資料庫
[ ] MCP
[ ] 完整 Agent
[ ] Fine-tuning
[ ] 回測功能
[ ] 交易下單
[ ] 完整投資組合損益
[ ] 進階條件選股
[ ] 社群功能
```

目前 MVP 的核心目標是：

> 使用者可以搜尋股票，進入股票詳情，問 AI 個股問題，AI 可以根據站內資料產生有結構、有資料時間、有風險提醒的回答。

---

## 21. 最終架構定位

目前 `aiStock` 的 AI 應用架構不是：

```text
完整 Agent 系統
RAG-first 系統
Fine-tuning 系統
MCP 工具平台
純聊天機器人
```

而是：

```text
頁面上下文
   +
結構化金融資料
   +
固定分析流程
   +
Prompt Template
   +
LLM 自然語言生成
```

最適合的命名：

```text
Structured Data-Driven AI Stock Analysis Assistant
結構化資料驅動的 AI 股票分析助手
```

這樣的架構最適合 MVP，因為：

```text
容易實作
可控性高
比較不容易幻覺
容易標示資料來源
容易逐步擴充成 RAG 或 Agent
符合金融產品需要謹慎回答的特性
```
