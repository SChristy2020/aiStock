<template>
  <main class="min-h-screen bg-[#f4f7fb] text-slate-950">
    <header class="sticky top-0 z-40 border-b border-slate-200 bg-white/95 px-4 py-3 backdrop-blur xl:hidden">
      <div class="flex items-center justify-between gap-3">
        <button class="grid size-10 place-items-center rounded-lg border border-slate-300 bg-white font-black text-slate-900" type="button" @click="isSidebarDrawerOpen = true" aria-label="開啟主選單">
          ☰
        </button>
        <RouterLink class="inline-flex min-w-0 items-center gap-2 text-slate-950 no-underline" to="/">
          <span class="grid size-9 shrink-0 place-items-center rounded-lg bg-slate-950 text-xs font-black text-cyan-200">AI</span>
          <span class="truncate font-black">AI 台股助理</span>
        </RouterLink>
        <div class="flex gap-2">
          <button class="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800" type="button" aria-label="開啟 AI Chat 面板" @click="isAuxDrawerOpen = true">
            對話
          </button>
          <button class="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 lg:hidden" type="button" aria-label="開啟目前股票資訊" @click="isInfoDrawerOpen = true">
            標的
          </button>
        </div>
      </div>
    </header>

    <div class="grid h-[calc(100vh-65px)] overflow-hidden bg-slate-100 grid-cols-[240px_248px_minmax(0,1fr)_304px] 2xl:grid-cols-[280px_276px_minmax(0,1fr)_330px] max-xl:grid-cols-[268px_minmax(0,1fr)] max-lg:grid-cols-1 xl:h-screen">
      <aside class="h-screen max-xl:hidden" aria-label="全站導覽">
        <AppSidebar embedded />
      </aside>

      <aside class="h-[calc(100vh-65px)] overflow-hidden border-r border-slate-200 bg-white max-lg:hidden xl:h-screen" aria-label="AI Chat 輔助面板">
        <div class="flex h-full min-h-0 flex-col">
          <div class="border-b border-slate-200 p-4">
            <button class="h-11 w-full rounded-lg bg-slate-950 text-sm font-black text-white transition hover:bg-slate-800" type="button" @click="startNewChat">
              新對話
            </button>
            <div class="mt-3 grid grid-cols-2 rounded-lg bg-slate-100 p-1">
              <button
                class="h-9 rounded-md text-sm font-black transition"
                :class="activeAuxPanel === 'history' ? 'bg-white text-slate-950 shadow-sm' : 'text-slate-500 hover:text-slate-900'"
                type="button"
                @click="activeAuxPanel = 'history'"
              >
                對話紀錄
              </button>
              <button
                class="h-9 rounded-md text-sm font-black transition"
                :class="activeAuxPanel === 'categories' ? 'bg-white text-slate-950 shadow-sm' : 'text-slate-500 hover:text-slate-900'"
                type="button"
                @click="activeAuxPanel = 'categories'"
              >
                分析分類
              </button>
            </div>
          </div>

          <div class="min-h-0 flex-1 overflow-y-auto p-4 [scrollbar-color:rgba(100,116,139,.55)_rgba(241,245,249,.9)] [scrollbar-width:thin]">
            <template v-if="activeAuxPanel === 'history'">
              <label class="sr-only" for="session-search">搜尋對話紀錄</label>
              <input
                id="session-search"
                v-model="sessionFilter"
                class="h-10 w-full rounded-lg border border-slate-300 bg-white px-3 text-sm font-semibold text-slate-950 outline-none placeholder:text-slate-400 focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
                placeholder="搜尋對話紀錄"
                type="search"
              />

              <section v-for="group in groupedSessions" :key="group.label" class="mt-5">
                <h2 class="mb-2 mt-0 text-xs font-black uppercase tracking-[.16em] text-slate-400">{{ group.label }}</h2>
                <article
                  v-for="session in group.items"
                  :key="session.id"
                  class="group mb-2 rounded-lg border transition"
                  :class="session.id === activeSessionId ? 'border-cyan-500 bg-cyan-50' : 'border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50'"
                >
                  <button class="w-full p-3 text-left" type="button" @click="selectSession(session.id)">
                    <div class="flex items-start justify-between gap-2">
                      <span class="min-w-0">
                        <span class="mb-1 inline-block rounded-md border border-slate-200 bg-slate-100 px-1.5 py-0.5 text-xs font-black text-slate-600">{{ typeLabel(session.type) }}</span>
                        <strong class="block truncate text-sm text-slate-950">{{ session.title }}</strong>
                      </span>
                      <button class="shrink-0 rounded-md px-2 py-1 text-xs font-black text-slate-400 opacity-0 transition hover:bg-rose-50 hover:text-rose-700 group-hover:opacity-100" type="button" @click.stop="deleteSession(session.id)">
                        刪除
                      </button>
                    </div>
                    <p class="m-0 mt-2 truncate text-xs text-slate-500">{{ session.relatedSymbols?.join(' / ') || '一般研究' }}</p>
                  </button>
                </article>
              </section>
            </template>

            <template v-else>
              <section class="grid gap-3">
                <button
                  v-for="category in analysisCategories"
                  :key="category.title"
                  class="rounded-lg border border-slate-200 bg-white p-4 text-left transition hover:border-cyan-400 hover:bg-cyan-50"
                  type="button"
                  @click="askCategoryQuestion(category)"
                >
                  <span class="flex items-center justify-between gap-3">
                    <strong class="text-base text-slate-950">{{ category.title }}</strong>
                    <span class="rounded-md border border-slate-200 bg-slate-100 px-2 py-1 text-xs font-black text-slate-500">{{ category.badge }}</span>
                  </span>
                  <span class="mt-2 block text-sm leading-6 text-slate-600">{{ category.description }}</span>
                </button>
              </section>
            </template>
          </div>
        </div>
      </aside>

      <section class="flex h-[calc(100vh-65px)] min-h-0 min-w-0 flex-col overflow-hidden bg-[#f4f7fb] xl:h-screen">
        <header class="z-20 shrink-0 border-b border-slate-200 bg-white/95 px-5 py-4 backdrop-blur max-sm:px-4">
          <div class="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4 max-lg:grid-cols-1">
            <div class="min-w-0">
              <p class="m-0 text-xs font-black uppercase tracking-[.18em] text-cyan-700">AI Chat Workspace</p>
              <h1 class="m-0 mt-1 truncate text-2xl font-black text-slate-950">{{ activeSession.title }}</h1>
            </div>
            <div class="flex flex-wrap justify-end gap-2 max-lg:justify-start">
              <button class="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 transition hover:border-slate-400 hover:bg-slate-50 lg:hidden" type="button" aria-label="開啟對話紀錄" @click="isAuxDrawerOpen = true">
                對話紀錄
              </button>
              <button class="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 transition hover:border-slate-400 hover:bg-slate-50 xl:hidden" type="button" aria-label="開啟全站導覽" @click="isSidebarDrawerOpen = true">
                全站導覽
              </button>
              <button class="h-10 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 transition hover:border-slate-400 hover:bg-slate-50 xl:hidden" type="button" aria-label="開啟股票資訊面板" @click="isInfoDrawerOpen = true">
                股票資訊
              </button>
            </div>
          </div>

          <form class="relative mt-4" @submit.prevent="submitHeaderSearch">
            <label class="sr-only" for="global-search">搜尋股票代號、股票名稱、類股、題材，或直接問 AI</label>
            <input
              id="global-search"
              v-model="headerQuery"
              class="h-12 w-full rounded-lg border border-slate-300 bg-white px-4 pr-24 text-sm font-semibold text-slate-950 outline-none transition placeholder:text-slate-400 focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
              placeholder="搜尋 2330、台積電、AI 伺服器，或直接問 AI..."
              type="search"
              @focus="isSearchFocused = true"
            />
            <button class="absolute right-2 top-2 h-8 rounded-md bg-slate-950 px-3 text-sm font-black text-white transition hover:bg-cyan-700" type="submit">
              問 AI
            </button>

            <div
              v-if="isSearchFocused && headerQuery.trim()"
              class="absolute left-0 right-0 top-14 z-30 rounded-lg border border-slate-200 bg-white p-2 shadow-2xl shadow-slate-900/12"
            >
              <button
                v-for="suggestion in searchSuggestions"
                :key="suggestion.label"
                class="flex min-h-12 w-full items-center justify-between gap-4 rounded-md px-3 py-2 text-left transition hover:bg-cyan-50"
                type="button"
                @mousedown.prevent="applySuggestion(suggestion)"
              >
                <span>
                  <strong class="block text-slate-950">{{ suggestion.label }}</strong>
                  <span class="text-sm text-slate-500">{{ suggestion.description }}</span>
                </span>
                <span class="rounded-md border border-slate-200 bg-slate-100 px-2 py-1 text-xs font-black text-slate-500">{{ suggestion.badge }}</span>
              </button>
            </div>
          </form>
        </header>

        <div class="min-h-0 flex-1 overflow-y-auto p-5 [scrollbar-color:rgba(100,116,139,.55)_rgba(241,245,249,.9)] [scrollbar-width:thin] max-sm:p-4">
          <div v-if="activeMessages.length === 0" class="mx-auto max-w-5xl">
            <p class="m-0 text-sm font-black uppercase tracking-[.16em] text-cyan-700">Quick Start</p>
            <h2 class="m-0 mt-2 text-4xl font-black text-slate-950 max-sm:text-3xl">你想研究什麼？</h2>
            <p class="m-0 mt-3 max-w-3xl leading-7 text-slate-600">可以輸入股票代號、公司名稱、類股或題材；AI 會把資料整理成結論、理由、風險與追蹤重點。</p>
            <div class="mt-5 grid grid-cols-2 gap-4 max-md:grid-cols-1">
              <section v-for="group in quickQuestionGroups" :key="group.title" class="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
                <h3 class="m-0 text-lg font-black text-slate-950">{{ group.title }}</h3>
                <div class="mt-3 grid gap-2">
                  <button
                    v-for="question in group.questions"
                    :key="question"
                    class="min-h-12 rounded-md border border-slate-200 bg-white px-3 py-2 text-left text-sm font-bold leading-6 text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50 hover:text-slate-950"
                    type="button"
                    @click="askInActiveSession(question)"
                  >
                    {{ question }}
                  </button>
                </div>
              </section>
            </div>
          </div>

          <article
            v-for="message in activeMessages"
            :key="message.id"
            class="mb-5 flex"
            :class="message.role === 'user' ? 'justify-end' : 'justify-start'"
          >
            <div
              class="max-w-[88%] rounded-lg border p-4 shadow-sm max-md:max-w-full"
              :class="message.role === 'user' ? 'border-cyan-700 bg-slate-950 text-white' : 'border-slate-200 bg-white text-slate-950'"
            >
              <p v-if="message.role === 'user'" class="m-0 whitespace-pre-line leading-7 text-slate-100">{{ message.text }}</p>

              <div v-else class="grid gap-4">
                <p v-if="message.answer?.lead" class="m-0 text-[1.05rem] font-semibold leading-8 text-slate-800">
                  {{ message.answer.lead }}
                </p>

                <ul v-if="message.answer?.highlights?.length" class="m-0 grid gap-2 list-none p-0 text-sm leading-7 text-slate-700">
                  <li
                    v-for="highlight in message.answer.highlights"
                    :key="`${highlight.label}-${highlight.value}`"
                    class="flex items-start gap-3"
                  >
                    <span class="mt-[0.55rem] h-1.5 w-1.5 shrink-0 rounded-full bg-cyan-400"></span>
                    <span class="font-bold text-slate-500">{{ highlight.label }}</span>
                    <span class="mx-1 text-slate-400">:</span>
                    <strong :class="highlightValueClass(highlight.tone)">{{ highlight.value }}</strong>
                  </li>
                </ul>

                <ul v-if="message.answer?.summaryLines?.length" class="m-0 grid gap-2 list-none p-0 text-sm leading-7 text-slate-700">
                  <li
                    v-for="line in message.answer.summaryLines"
                    :key="line"
                    class="flex items-start gap-3"
                  >
                    <span class="mt-[0.35rem] shrink-0 font-black text-slate-500">-</span>
                    <span>{{ line }}</span>
                  </li>
                </ul>

                <div v-if="message.sections?.length" class="grid gap-3">
                  <section
                    v-for="section in message.sections"
                    :key="section.title"
                    class="rounded-lg border border-slate-200 bg-slate-50 p-3"
                  >
                    <h3 class="m-0 text-sm font-black tracking-[.02em] text-slate-950">{{ section.title }}</h3>
                    <ul
                      v-if="sectionContentLines(section.content).length > 1"
                      class="m-0 mt-2 grid gap-2 list-none p-0 text-sm font-semibold leading-6 text-slate-700"
                    >
                      <li
                        v-for="line in sectionContentLines(section.content)"
                        :key="line"
                        class="flex items-start gap-2"
                      >
                        <span class="mt-[0.45rem] h-1.5 w-1.5 shrink-0 rounded-full bg-slate-400"></span>
                        <span>{{ line }}</span>
                      </li>
                    </ul>
                    <p v-else class="m-0 mt-2 text-sm font-semibold leading-6 text-slate-700">{{ section.content }}</p>
                  </section>
                </div>
              </div>

              <div v-if="shouldShowAnswerContext(message.context)" class="mt-4 grid gap-3">
                <StockAnswerCard v-if="message.context.kind === 'stock'" :stock="message.context.data" @select="selectStockContext" />
                <SectorAnswerCard v-else-if="message.context.kind === 'sector'" :sector="message.context.data" @select-stock="selectStockContext" />
                <ContextMetrics :metrics="message.context.metrics" />
              </div>

              <div v-if="message.role === 'assistant'" class="mt-4 rounded-md border border-slate-200 bg-slate-50 p-3 text-xs font-bold leading-5 text-slate-500">
                <p class="m-0">資料時間：{{ dataTimestamp }}</p>
                <p class="m-0 mt-1">資料來源：TWSE / 公開資訊觀測站 / 新聞摘要示意資料</p>
                <p class="m-0 mt-1">此內容為資訊整理與分析輔助，非買賣建議。</p>
              </div>

              <div v-if="message.role === 'assistant'" class="mt-4 flex flex-wrap gap-2">
                <button
                  v-for="followUp in message.followUps?.length ? message.followUps : followUpsFor(message.context)"
                  :key="followUp"
                  class="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-bold text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50 hover:text-slate-950"
                  type="button"
                  @click="askInActiveSession(followUp)"
                >
                  {{ followUp }}
                </button>
              </div>
            </div>
          </article>

          <article v-if="isAnswering" class="mb-5 max-w-[86%] rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
            <div class="flex items-center gap-2 text-sm font-bold text-slate-600">
              <span class="size-2 animate-pulse rounded-full bg-cyan-600"></span>
              AI 正在整理股票卡片、圖表與指標
            </div>
          </article>
        </div>

        <form class="sticky bottom-0 z-20 shrink-0 border-t border-slate-200 bg-white p-4 shadow-[0_-10px_24px_rgba(15,23,42,0.06)]" @submit.prevent="askInActiveSession()">
          <div class="grid grid-cols-[minmax(0,1fr)_96px] gap-3 max-sm:grid-cols-1">
            <label class="sr-only" for="chat-input">輸入追問</label>
            <input
              id="chat-input"
              v-model="chatDraft"
              class="h-12 rounded-lg border border-slate-300 bg-white px-4 text-sm font-semibold text-slate-950 outline-none transition placeholder:text-slate-400 focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
              placeholder="輸入追問，例如：風險在哪？適合短線還是長線？"
              type="text"
            />
            <button class="h-12 rounded-lg bg-slate-950 px-4 font-black text-white transition hover:bg-cyan-700" type="submit">
              送出
            </button>
          </div>
        </form>
      </section>

      <aside class="h-screen overflow-y-auto border-l border-slate-200 bg-white p-4 [scrollbar-color:rgba(100,116,139,.55)_rgba(241,245,249,.9)] [scrollbar-width:thin] max-xl:hidden" aria-label="目前股票資訊">
        <p class="m-0 text-xs font-black uppercase tracking-[.18em] text-cyan-700">Stock Panel</p>
        <StockInfoPanel
          :panel="activeRightPanel"
          @select-stock="selectStockContext"
          @open-detail="openStockDetail"
        />
      </aside>
    </div>

    <div v-if="isSidebarDrawerOpen" class="fixed inset-0 z-50 bg-slate-950/45 xl:hidden" @click.self="isSidebarDrawerOpen = false">
      <aside class="h-full w-[min(320px,88vw)] overflow-y-auto bg-slate-950 shadow-2xl">
        <AppSidebar embedded />
      </aside>
    </div>

    <div v-if="isAuxDrawerOpen" class="fixed inset-0 z-50 bg-slate-950/45 lg:hidden" @click.self="isAuxDrawerOpen = false">
      <aside class="ml-auto h-full w-[min(360px,92vw)] overflow-y-auto bg-white p-4 shadow-2xl">
        <div class="mb-4 flex items-center justify-between gap-3">
          <strong class="text-lg font-black text-slate-950">AI Chat 面板</strong>
          <button class="grid size-9 place-items-center rounded-lg border border-slate-300 bg-white font-black text-slate-700" type="button" @click="isAuxDrawerOpen = false" aria-label="關閉 AI Chat 面板">
            ×
          </button>
        </div>
        <div class="grid grid-cols-2 rounded-lg bg-slate-100 p-1">
          <button
            class="h-9 rounded-md text-sm font-black transition"
            :class="activeAuxPanel === 'history' ? 'bg-white text-slate-950 shadow-sm' : 'text-slate-500'"
            type="button"
            @click="activeAuxPanel = 'history'"
          >
            對話紀錄
          </button>
          <button
            class="h-9 rounded-md text-sm font-black transition"
            :class="activeAuxPanel === 'categories' ? 'bg-white text-slate-950 shadow-sm' : 'text-slate-500'"
            type="button"
            @click="activeAuxPanel = 'categories'"
          >
            分析分類
          </button>
        </div>

        <div v-if="activeAuxPanel === 'history'" class="mt-4">
          <button class="mb-3 h-11 w-full rounded-lg bg-slate-950 text-sm font-black text-white" type="button" @click="startNewChat">
            新對話
          </button>
          <input
            v-model="sessionFilter"
            class="h-10 w-full rounded-lg border border-slate-300 bg-white px-3 text-sm font-semibold text-slate-950 outline-none placeholder:text-slate-400 focus:border-cyan-500"
            placeholder="搜尋對話紀錄"
            type="search"
          />
          <section v-for="group in groupedSessions" :key="group.label" class="mt-5">
            <h2 class="mb-2 mt-0 text-xs font-black uppercase tracking-[.16em] text-slate-400">{{ group.label }}</h2>
            <button
              v-for="session in group.items"
              :key="session.id"
              class="mb-2 w-full rounded-lg border p-3 text-left transition"
              :class="session.id === activeSessionId ? 'border-cyan-500 bg-cyan-50' : 'border-slate-200 bg-white'"
              type="button"
              @click="selectSession(session.id)"
            >
              <span class="mb-1 inline-block rounded-md border border-slate-200 bg-slate-100 px-1.5 py-0.5 text-xs font-black text-slate-600">{{ typeLabel(session.type) }}</span>
              <strong class="block truncate text-sm text-slate-950">{{ session.title }}</strong>
              <span class="mt-2 block truncate text-xs text-slate-500">{{ session.relatedSymbols?.join(' / ') || '一般研究' }}</span>
            </button>
          </section>
        </div>

        <section v-else class="mt-4 grid gap-3">
          <button
            v-for="category in analysisCategories"
            :key="category.title"
            class="rounded-lg border border-slate-200 bg-white p-4 text-left"
            type="button"
            @click="askCategoryQuestion(category)"
          >
            <strong class="text-base text-slate-950">{{ category.title }}</strong>
            <span class="mt-2 block text-sm leading-6 text-slate-600">{{ category.description }}</span>
          </button>
        </section>
      </aside>
    </div>

    <div v-if="isInfoDrawerOpen" class="fixed inset-0 z-50 bg-slate-950/45 xl:hidden" @click.self="isInfoDrawerOpen = false">
      <aside class="ml-auto h-full w-[min(390px,94vw)] overflow-y-auto bg-white p-4 shadow-2xl">
        <div class="mb-4 flex items-center justify-between gap-3">
          <strong class="text-lg font-black text-slate-950">目前股票資訊</strong>
          <button class="grid size-9 place-items-center rounded-lg border border-slate-300 bg-white font-black text-slate-700" type="button" @click="isInfoDrawerOpen = false" aria-label="關閉股票資訊">
            ×
          </button>
        </div>
        <StockInfoPanel
          :panel="activeRightPanel"
          @select-stock="selectStockContext"
          @open-detail="openStockDetail"
        />
      </aside>
    </div>

    <Teleport to="body">
      <div
        v-if="isStockDetailOpen"
        class="fixed inset-0 z-[60] bg-slate-950/65 p-4 backdrop-blur-sm"
        @click.self="closeStockDetail"
      >
        <section class="relative mx-auto mt-[6vh] w-[min(1440px,100%)] overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl shadow-slate-950/20">
          <button
            class="absolute right-5 top-5 z-10 grid size-10 place-items-center rounded-lg border border-slate-300 bg-white text-lg font-black text-slate-700 transition hover:border-slate-400 hover:bg-slate-100"
            type="button"
            @click="closeStockDetail"
            aria-label="關閉個股詳情"
          >
            ×
          </button>
          <div class="max-h-[88vh] overflow-y-auto p-5 pt-16">
            <StockDetailPanel :symbol="detailStock?.symbol || '2330'" />
          </div>
        </section>
        <section v-if="false" class="mx-auto mt-[6vh] w-[min(920px,100%)] overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl shadow-slate-950/20">
          <header class="flex items-start justify-between gap-4 border-b border-slate-200 bg-slate-50 px-5 py-4">
            <div class="min-w-0">
              <p class="m-0 text-xs font-black uppercase tracking-[.18em] text-cyan-700">個股詳情</p>
              <h2 class="m-0 mt-1 truncate text-2xl font-black text-slate-950">
                {{ detailStock?.name || '個股資料' }}
              </h2>
              <p class="m-0 mt-1 text-sm font-bold text-slate-500">
                {{ detailStock?.symbol || '-' }} · {{ detailStock?.industry || '-' }}
              </p>
            </div>
            <button
              class="grid size-10 place-items-center rounded-lg border border-slate-300 bg-white text-lg font-black text-slate-700 transition hover:border-slate-400 hover:bg-slate-100"
              type="button"
              @click="closeStockDetail"
              aria-label="關閉個股詳情"
            >
              ×
            </button>
          </header>

          <div v-if="detailStock" class="grid gap-5 p-5 lg:grid-cols-[minmax(0,1.1fr)_320px]">
            <div class="grid gap-4">
              <section class="rounded-xl border border-slate-200 bg-slate-50 p-5">
                <div class="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <p class="m-0 text-sm font-black text-cyan-700">{{ detailStock.symbol }}</p>
                    <h3 class="m-0 mt-1 text-4xl font-black text-slate-950">{{ detailStock.name }}</h3>
                    <p class="m-0 mt-3 max-w-3xl text-sm leading-7 text-slate-600">{{ detailStock.summary }}</p>
                  </div>
                  <div class="text-right">
                    <strong class="block text-4xl font-black tabular-nums text-slate-950">{{ detailStock.price }}</strong>
                    <span
                      class="mt-1 block text-lg font-black tabular-nums"
                      :class="detailStock.change.startsWith('-') ? 'text-emerald-700' : 'text-rose-700'"
                    >
                      {{ detailStock.change }}
                    </span>
                  </div>
                </div>
              </section>

              <section class="grid gap-3 rounded-xl border border-slate-200 bg-white p-5">
                <div class="grid grid-cols-2 gap-3 md:grid-cols-4">
                  <div
                    v-for="metric in detailStock.metrics"
                    :key="metric.label"
                    class="rounded-lg border border-slate-200 bg-slate-50 p-3"
                  >
                    <span class="block text-xs font-bold text-slate-500">{{ metric.label }}</span>
                    <strong class="mt-1 block text-xl font-black tabular-nums text-slate-950">{{ metric.value }}</strong>
                  </div>
                </div>

                <div class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-slate-500">近期走勢</p>
                  <MiniChart class="mt-3" :points="detailStock.points" />
                </div>
              </section>
            </div>

            <aside class="grid gap-4">
              <section class="rounded-xl border border-slate-200 bg-slate-50 p-5">
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-slate-500">基本資料</p>
                <InfoRows class="mt-3" :items="detailStock.info" />
              </section>

              <section class="rounded-xl border border-slate-200 bg-slate-50 p-5">
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-slate-500">說明</p>
                <p class="m-0 mt-3 text-sm leading-7 text-slate-600">
                  這個跳窗會沿用右側面板目前顯示的股票資料，方便你快速看價格、技術指標與描述，再決定要不要直接問 AI 或加入自選。
                </p>
              </section>

              <section class="rounded-xl border border-slate-200 bg-slate-50 p-5">
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-slate-500">資料時間</p>
                <p class="m-0 mt-3 text-sm font-bold leading-7 text-slate-700">
                  {{ dataTimestamp || '目前為示意資料' }}
                </p>
              </section>
            </aside>
          </div>
        </section>
      </div>
    </Teleport>
  </main>
</template>

<script setup>
import { computed, defineComponent, h, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppSidebar from '../../../components/AppSidebar.vue'
import StockDetailPanel from '../../../components/StockDetailPanel.vue'
import { createChat, fetchStockContext as fetchOfficialStockContext } from '../api/chatApi'
import { useAIContextStore } from '../composables/useAIContextStore'
import { normalizeChatResponse } from '../mappers/chatResponseMapper'
import { parseChatRouteQuery } from '../mappers/chatContextMapper'

const route = useRoute()
const router = useRouter()
const aiContextStore = useAIContextStore()
const headerQuery = ref('')
const chatDraft = ref('')
const sessionFilter = ref('')
const activeSessionId = ref('new')
const activeAuxPanel = ref('history')
const isAnswering = ref(false)
const isSearchFocused = ref(false)
const isSidebarDrawerOpen = ref(false)
const isAuxDrawerOpen = ref(false)
const isInfoDrawerOpen = ref(false)
const isStockDetailOpen = ref(false)
const rightPanel = ref({ kind: 'stock', data: null })
const detailStock = ref(null)
const dataTimestamp = ref('')
const routeChatContext = ref(null)

const stocks = {
  2330: makeStock('2330', '台積電', '986.00', '+0.72%', '半導體', '量能維持高檔，AI 需求與先進製程題材仍是主要支撐。短線觀察 970 附近承接力與外資買賣超。', [962, 968, 975, 971, 982, 986, 984, 991]),
  2317: makeStock('2317', '鴻海', '176.00', '+1.10%', '電子代工', 'AI 伺服器與電動車題材支撐中長期評價，短線重點看法人買盤、量能延續與關鍵均線支撐。', [168, 170, 172, 171, 174, 176, 175, 178]),
  2454: makeStock('2454', '聯發科', '1,295.00', '+1.17%', '半導體', '手機晶片與邊緣 AI 平台出貨升溫，法人關注下半年產品組合與毛利率表現。短線仍要留意高價股波動與資金輪動速度。', [1240, 1255, 1270, 1265, 1288, 1295, 1284, 1302]),
  2382: makeStock('2382', '廣達', '291.50', '+1.82%', 'AI 伺服器', 'AI 伺服器出貨能見度支撐評價，股價沿短均上攻。留意高檔震盪與法人籌碼是否延續。', [279, 282, 285, 284, 288, 291, 290, 294]),
  6669: makeStock('6669', '緯穎', '2,420', '+5.40%', 'AI 伺服器', '高價 AI 伺服器指標股，營收成長性強但波動也大。適合用分批與停損控制追價風險。', [2250, 2280, 2315, 2360, 2335, 2390, 2420, 2460]),
  2881: makeStock('2881', '富邦金', '78.10', '-0.38%', '金融', '金融股適合用股息、淨值比與利率循環觀察。短線彈性較小，但長期配置穩定度較高。', [77, 78, 78.5, 78.1, 77.8, 78.2, 78.1, 78.4]),
}

const sectors = {
  ai: {
    name: 'AI 伺服器類股',
    type: 'sector',
    summary: 'AI 伺服器仍是台股資金主軸，但高位股容易震盪。追價前要確認量能、訂單能見度與法人籌碼是否同步。',
    stocks: [stocks['2382'], stocks['6669'], stocks['2330']],
    info: [
      { label: '資金方向', value: '偏多輪動' },
      { label: '代表股票', value: '2382 / 6669 / 2330' },
      { label: '主要風險', value: '漲多修正' },
      { label: '策略', value: '拉回分批' },
    ],
    metrics: [
      { label: '題材熱度', value: '92' },
      { label: '資金強度', value: '偏強' },
      { label: '波動', value: '中高' },
      { label: '追價風險', value: '高' },
    ],
  },
  finance: {
    name: '金融股',
    type: 'sector',
    summary: '金融股較適合長期現金流配置，重點看股息政策、淨值比、利率環境與壽險投資收益。',
    stocks: [stocks['2881']],
    info: [
      { label: '資金方向', value: '防禦配置' },
      { label: '代表股票', value: '2881' },
      { label: '主要風險', value: '利率與匯率' },
      { label: '策略', value: '長期分批' },
    ],
    metrics: [
      { label: '股息吸引力', value: '中高' },
      { label: '波動', value: '中低' },
      { label: '景氣敏感', value: '中' },
      { label: '適合屬性', value: '穩健' },
    ],
  },
}

const personalContext = {
  name: '個人化投資建議',
  summary: '如果尚未設定投資偏好，可以先用風險承受度、投資年限、現金流需求與是否能接受波動來建立初步方向。',
  stocks: [stocks['2330'], stocks['2881'], stocks['2382']],
  info: [
    { label: '第一步', value: '設定投資偏好' },
    { label: '新手方向', value: '權值股 / ETF / 高股息' },
    { label: '風險控制', value: '分批與停損' },
    { label: '追蹤', value: '建立觀察清單' },
  ],
  metrics: [
    { label: '風險', value: '待設定' },
    { label: '週期', value: '待設定' },
    { label: '現金流', value: '待設定' },
    { label: '偏好', value: '待設定' },
  ],
}

const analysisCategories = [
  {
    title: '基本面分析',
    badge: '財報',
    description: '整理營收、EPS、毛利率、本益比與殖利率，適合判斷中長期體質。',
    question: '請用基本面分析 2330 台積電',
  },
  {
    title: '技術面分析',
    badge: '量價',
    description: '觀察均線位置、RSI、MACD 與量價關係，適合短線追蹤。',
    question: '請用技術面分析 2330 台積電',
  },
  {
    title: '籌碼面分析',
    badge: '法人',
    description: '檢查外資、投信、自營商與融資融券變化，判斷資金態度。',
    question: '請用籌碼面分析 2330 台積電',
  },
  {
    title: '新聞摘要',
    badge: '事件',
    description: '摘要近期新聞與可能影響，避免只看價格忽略事件風險。',
    question: '最近台積電有哪些重要新聞？',
  },
  {
    title: '風險檢查',
    badge: '風控',
    description: '列出產業、股價過熱、籌碼轉弱與財報不如預期等追蹤重點。',
    question: '這檔股票有哪些風險？',
  },
]

const sessions = ref([
  {
    id: 'new',
    title: '新的 AI 對話',
    type: 'general',
    relatedSymbols: [],
    createdAt: '2026-05-29T15:30:00+08:00',
    updatedAt: '2026-05-29T15:30:00+08:00',
    isFavorite: false,
    messages: [],
  },
  makeSession('s1', '台積電最近可以買嗎？', 'stock', ['2330'], 'today', [
    userMessage('請分析 2330 台積電'),
    assistantMessage('台積電目前仍偏多整理。重點是月線、量能與外資籌碼是否同步支撐，短線可把 970 視為第一道防守。', stockContext(stocks['2330'])),
  ]),
  makeSession('s2', 'AI 伺服器還能追嗎？', 'sector', ['2382', '6669'], 'today', [
    userMessage('近期 AI 伺服器類股還能追嗎？'),
    assistantMessage('AI 伺服器仍是資金主軸，但高位股震盪加大。比較好的方式是等拉回短均或量縮整理後再分批。', sectorContext(sectors.ai)),
  ]),
  makeSession('s3', '金融股適合長期嗎？', 'sector', ['2881'], 'week', []),
  makeSession('s4', '我的投資適合度', 'portfolio', [], 'favorite', []),
])

const quickQuestionGroups = [
  {
    title: '市場總覽',
    questions: ['今日台股為什麼漲跌？', '今天資金流向哪些類股？', '近期台股有哪些熱門題材？', '大盤目前偏多還是偏空？'],
  },
  {
    title: '類股研究',
    questions: ['AI 伺服器類股還能追嗎？', '半導體族群目前適合進場嗎？', '金融股適合長期投資嗎？', '高股息 ETF 現在還適合存嗎？'],
  },
  {
    title: '個股分析',
    questions: ['幫我分析 2330 台積電', '這檔股票最近為什麼上漲？', '這檔股票有哪些風險？', '這檔股票適合短線還是長線？'],
  },
  {
    title: '個人化投資',
    questions: ['我適合投資哪些股票？', '我是新手，該從哪些台股開始研究？', '我想穩定領股息，有哪些方向？', '幫我建立一份觀察清單'],
  },
]

const activeSession = computed(() => sessions.value.find((session) => session.id === activeSessionId.value) || sessions.value[0])
const activeMessages = computed(() => activeSession.value.messages)
const activeRightPanel = computed(() => rightPanel.value.data ? rightPanel.value : { kind: 'stock', data: stocks['2330'] })
const filteredSessions = computed(() => {
  const keyword = sessionFilter.value.trim().toLowerCase()
  if (!keyword) return sessions.value
  return sessions.value.filter((session) => {
    return session.title.toLowerCase().includes(keyword) || session.relatedSymbols?.some((symbol) => symbol.includes(keyword))
  })
})
const groupedSessions = computed(() => [
  { label: '今日', items: filteredSessions.value.filter((session) => session.bucket === 'today' || session.id === 'new') },
  { label: '本週', items: filteredSessions.value.filter((session) => session.bucket === 'week') },
  { label: '收藏', items: filteredSessions.value.filter((session) => session.isFavorite || session.bucket === 'favorite') },
].filter((group) => group.items.length))
const searchIntent = computed(() => classifyInput(headerQuery.value))
const searchSuggestions = computed(() => buildSuggestions(headerQuery.value, searchIntent.value))

onMounted(() => {
  rightPanel.value = { kind: 'stock', data: stocks['2330'] }
  const { question, context } = parseChatRouteQuery(route.query)
  aiContextStore.syncFromRouteContext(context, question)
  routeChatContext.value = aiContextStore.state.routeContext || context
  const entityId = context?.pageContext?.entityId
  if (entityId && stocks[entityId]) {
    rightPanel.value = { kind: 'stock', data: stocks[entityId] }
  }
  if (question) {
    headerQuery.value = question
    submitHeaderSearch()
    return
  }
  refreshSessionStockView(activeSession.value)
})

watch(activeSession, (session) => {
  const context = [...session.messages].reverse().find((message) => message.context)?.context
  if (context) rightPanel.value = { kind: context.kind, data: context.data }
})

function submitHeaderSearch() {
  const text = headerQuery.value.trim()
  if (!text) return
  createSessionWithQuestion(text)
  headerQuery.value = ''
  isSearchFocused.value = false
  isAuxDrawerOpen.value = false
}

function applySuggestion(suggestion) {
  createSessionWithQuestion(suggestion.query)
  headerQuery.value = ''
  isSearchFocused.value = false
  isAuxDrawerOpen.value = false
}

function startNewChat() {
  const session = {
    id: `s${Date.now()}`,
    title: '新的 AI 對話',
    type: 'general',
    relatedSymbols: [],
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    isFavorite: false,
    bucket: 'today',
    messages: [],
  }
  sessions.value.unshift(session)
  activeSessionId.value = session.id
  chatDraft.value = ''
  activeAuxPanel.value = 'history'
  isSidebarDrawerOpen.value = false
  isAuxDrawerOpen.value = false
}

function createSessionWithQuestion(text) {
  const intent = classifyInput(text)
  const context = resolveContext(intent, text)
  const session = {
    id: `s${Date.now()}`,
    title: buildSessionTitle(text, intent),
    type: mapIntentToSessionType(intent.type),
    relatedSymbols: context.kind === 'stock' ? [context.data.symbol] : context.data.stocks?.map((stock) => stock.symbol) || [],
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    isFavorite: false,
    bucket: 'today',
    messages: [],
  }
  sessions.value.unshift(session)
  activeSessionId.value = session.id
  activeAuxPanel.value = 'history'
  isSidebarDrawerOpen.value = false
  isAuxDrawerOpen.value = false
  isInfoDrawerOpen.value = false
  sendQuestionToSession(session, text, context)
}

function askInActiveSession(preset = '') {
  const text = (preset || chatDraft.value).trim()
  if (!text) return
  const context = resolveContext(classifyInput(text), text)
  sendQuestionToSession(activeSession.value, text, context)
  chatDraft.value = ''
  isAuxDrawerOpen.value = false
}

async function sendQuestionToSession(session, text, context) {
  if (isAnswering.value) return
  const intent = classifyInput(text)
  session.messages.push(userMessage(text))
  session.title = session.title === '新的 AI 對話' ? buildSessionTitle(text, intent) : session.title
  session.type = mapIntentToSessionType(intent.type)
  session.relatedSymbols = context.kind === 'stock' ? [context.data.symbol] : context.data.stocks?.map((stock) => stock.symbol) || []
  session.updatedAt = new Date().toISOString()
  aiContextStore.setRecentPrompt(text)
  if (context.kind === 'stock') aiContextStore.setCurrentStock(context.data.symbol)
  if (context.kind === 'sector') aiContextStore.setCurrentSector(context.data.name)
  rightPanel.value = { kind: context.kind, data: context.data }
  isAnswering.value = true

  try {
    const stockContextPromise = context.kind === 'stock'
      ? hydrateStockContext(context.data.symbol, context.data)
      : Promise.resolve(null)
    const [responsePayload, hydratedStock] = await Promise.all([
      createChat(buildApiPayload(session, text, context)),
      stockContextPromise,
    ])
    const effectiveContext = hydratedStock ? stockContext(hydratedStock) : context
    const response = normalizeChatResponse(responsePayload)
    dataTimestamp.value = response.dataTimestamp || ''
    if (hydratedStock) {
      session.relatedSymbols = [hydratedStock.symbol]
      rightPanel.value = { kind: 'stock', data: hydratedStock }
    }
    session.messages.push(
      assistantMessage('', effectiveContext, {
        answer: response.answer,
        sections: response.sections,
        dataTimestamp: response.dataTimestamp,
        sources: response.sources,
        followUps: response.followUps,
        usedContext: response.usedContext,
      }),
    )
    if (hydratedStock) {
      syncSessionStockSnapshot(session, hydratedStock)
    }
  } catch (error) {
    session.messages.push(
      assistantMessage(
        `目前無法取得 AI 回答。\n\n錯誤訊息：${error instanceof Error ? error.message : '未知錯誤'}`,
        context,
        {
          answer: {
            lead: 'AI 服務請求失敗，這次先無法完成回覆。',
            highlights: [
              { label: '狀態', value: '請求失敗', tone: 'warning' },
            ],
            summaryLines: [
              error instanceof Error ? error.message : '未知錯誤',
            ],
          },
          sections: [],
          dataTimestamp: '',
          sources: [{ label: 'frontend fallback', detail: 'chat api request failed' }],
          followUps: [],
        },
      ),
    )
  } finally {
    isAnswering.value = false
  }
}

function selectSession(id) {
  activeSessionId.value = id
  isAuxDrawerOpen.value = false
  refreshSessionStockView(sessions.value.find((session) => session.id === id))
}

function deleteSession(id) {
  if (sessions.value.length <= 1) return
  const index = sessions.value.findIndex((session) => session.id === id)
  if (index === -1) return
  sessions.value.splice(index, 1)
  if (activeSessionId.value === id) {
    activeSessionId.value = sessions.value[0].id
  }
}

function selectStockContext(stock) {
  aiContextStore.setCurrentStock(stock.symbol)
  rightPanel.value = { kind: 'stock', data: stock }
  isInfoDrawerOpen.value = false
}

function openStockDetail(stock = rightPanel.value.data || stocks['2330']) {
  detailStock.value = stock
  isStockDetailOpen.value = true
}

function closeStockDetail() {
  isStockDetailOpen.value = false
}

function askCategoryQuestion(category) {
  askInActiveSession(category.question)
  activeAuxPanel.value = 'history'
  isAuxDrawerOpen.value = false
}

function classifyInput(text) {
  const value = text.trim()
  const stockCode = value.match(/(?:^|[^\d])(\d{4})(?:[^\d]|$)/)?.[1]
  const stockByCode = stockCode ? stocks[stockCode] : null
  const stockByName = Object.values(stocks).find((stock) => value.includes(stock.name))
  if (stockByCode) return { type: 'stockCode', stock: stockByCode }
  if (stockCode) return { type: 'stockCode', symbol: stockCode }
  if (stockByName) return { type: 'stockName', stock: stockByName }
  if (/AI|伺服器|半導體/i.test(value)) return { type: 'sector', sector: sectors.ai }
  if (/金融|金控|銀行/.test(value)) return { type: 'sector', sector: sectors.finance }
  if (/我適合|新手|投資偏好|推薦|觀察清單|自選股/.test(value)) return { type: 'personal' }
  if (/大盤|台股|漲跌|資金流|熱門題材/.test(value)) return { type: 'market' }
  return { type: 'general' }
}

function resolveContext(intent) {
  if (intent.stock) return stockContext(intent.stock)
  if (intent.symbol) return stockContext(createPlaceholderStock(intent.symbol))
  if (intent.sector) return sectorContext(intent.sector)
  if (intent.type === 'personal') return sectorContext(personalContext)
  if (intent.type === 'market') return sectorContext({
    name: '台股大盤',
    summary: '大盤分析會先看權值股、成交量、資金流向與類股輪動，再判斷偏多或偏空。',
    stocks: [stocks['2330'], stocks['2382'], stocks['2881']],
    info: [
      { label: '觀察重點', value: '權值股 / 量能' },
      { label: '資金方向', value: '電子較強' },
      { label: '風險', value: '高檔震盪' },
      { label: '策略', value: '等待確認' },
    ],
    metrics: [
      { label: '大盤方向', value: '偏多整理' },
      { label: '成交量', value: '溫和' },
      { label: '類股輪動', value: '快速' },
      { label: '風險', value: '中' },
    ],
  })
  return sectorContext(sectors.ai)
}

function buildSuggestions(text, intent) {
  if (!text.trim()) return []
  if (intent.stock) {
    return [
      { label: `${intent.stock.symbol} ${intent.stock.name}`, description: '查看個股分析', badge: '股票', query: `幫我分析 ${intent.stock.symbol} ${intent.stock.name}` },
      { label: `問 AI：${intent.stock.name} 最近可以買嗎？`, description: '建立新對話並顯示右側個股面板', badge: 'AI', query: `${intent.stock.name} 最近可以買嗎？` },
    ]
  }
  if (intent.symbol) {
    return [
      { label: `${intent.symbol}`, description: '查看指定股票分析', badge: '股票', query: `幫我分析 ${intent.symbol}` },
      { label: `問 AI：${intent.symbol} 現在適合買嗎？`, description: '建立新對話並顯示右側個股面板', badge: 'AI', query: `${intent.symbol} 現在適合買嗎？` },
    ]
  }
  if (intent.type === 'sector') {
    return [
      { label: intent.sector.name, description: '查看類股分析與代表股票', badge: '類股', query: `${intent.sector.name} 還能追嗎？` },
      { label: '比較代表股票', description: '建立類股研究對話', badge: 'AI', query: `幫我比較 ${intent.sector.name} 的代表股票` },
    ]
  }
  return [
    { label: text, description: '直接問 AI 台股助理', badge: typeLabel(mapIntentToSessionType(intent.type)), query: text },
  ]
}

function buildAnswer(text, context) {
  if (context.kind === 'stock') {
    const stock = context.data
    return `結論
- ${stock.name}（${stock.symbol}）目前仍可列入觀察，但不適合只用單一訊號追價。
- 價格、題材與法人籌碼需要一起確認，短線重點是量能是否延續。

目前股價狀態
- 參考價格：${stock.price}
- 今日漲跌：${stock.change}
- 觀察區間：支撐 ${stock.info.find((item) => item.label === '支撐')?.value}，壓力 ${stock.info.find((item) => item.label === '壓力')?.value}

基本面觀察
- ${stock.industry} 仍是主要產業脈絡，後續要追營收動能與獲利率變化。

技術面觀察
- 目前適合看短均線與量價是否同步，若量縮跌破支撐要降低追價假設。

籌碼面觀察
- ${stock.info.find((item) => item.label === '籌碼')?.value}，但仍要確認是否連續而不是單日訊號。

風險提醒
- 高檔股容易遇到估值與獲利了結壓力，建議把停損或分批規則先設定好。

可追蹤重點
- 接下來看成交量、法人連續性、產業新聞與月營收。`
  }
  return `結論
- 針對「${text}」，目前要先看資金是否持續流入，以及代表股是否同步轉強。
- 如果只有少數高位股撐盤，追價風險會比類股全面轉強更高。

今日表現
- ${context.data.summary}

資金流向
- 先看成交量是否放大，並確認資金是集中在龍頭還是擴散到中小型成分股。

題材與新聞
- 題材若有新聞延續性，通常比較容易支撐多日行情；若只是單日消息，容易震盪。

族群內比較
- 優先比較強勢股、落後補漲股與波動過大的股票，避免只追最熱標的。

風險提醒
- 類股漲多時要留意隔日開高走低、法人反手與國際市場回檔。

可追蹤重點
- 接下來看代表股票、成交量、新聞延續性與是否有資金輪動。`
}

function buildSessionTitle(text, intent) {
  const prefix = typeLabel(mapIntentToSessionType(intent.type))
  return `[${prefix}] ${text}`.slice(0, 32)
}

function mapIntentToSessionType(type) {
  if (type === 'stockCode' || type === 'stockName') return 'stock'
  if (type === 'sector') return 'sector'
  if (type === 'personal') return 'portfolio'
  if (type === 'market') return 'market'
  return 'general'
}

function typeLabel(type) {
  return {
    market: '大盤',
    stock: '個股',
    sector: '類股',
    portfolio: '個人',
    general: '一般',
  }[type] || '一般'
}

function followUpsFor(context) {
  if (context?.kind === 'stock') return ['這檔股票有哪些風險？', '適合短線還是長線？', '幫我找支撐與壓力']
  return ['代表股票有哪些？', '現在適合追嗎？', '幫我建立觀察清單']
}

function buildApiPayload(session, question, context) {
  const requestContext = aiContextStore.buildRequestContext({
    pageContext: routeChatContext.value?.pageContext || inferPageContextFromContext(context),
    entityContext: inferEntityContext(context),
    userContext: {
      selectedSymbols: routeChatContext.value?.uiContext?.selectedSymbols || (context.kind === 'stock' ? [context.data.symbol] : context.data.stocks?.map((stock) => stock.symbol) || []),
      selectedFilters: routeChatContext.value?.uiContext?.selectedFilters || [],
      selectedNewsIds: routeChatContext.value?.uiContext?.selectedNewsIds || [],
      watchlistIds: routeChatContext.value?.pageContext?.pageType === 'watchlist' ? ['default-watchlist'] : [],
    },
  })

  return {
    question,
    message: question,
    sessionId: session.id,
    userId: 'demo-user',
    symbol: requestContext.entityContext?.symbol || null,
    ...requestContext,
  }
}

function inferPageContextFromContext(context) {
  if (context.kind === 'stock') {
    return {
      pageType: 'stock',
      entityType: 'stock',
      entityId: context.data.symbol,
      sourceView: 'ChatWorkspace',
    }
  }

  return {
    pageType: 'sector',
    entityType: 'sector',
    entityId: context.data.name,
    sourceView: 'ChatWorkspace',
  }
}

function inferEntityContext(context) {
  if (context.kind === 'stock') {
    return {
      symbol: context.data.symbol,
      name: context.data.name,
      details: {
        industry: context.data.industry,
      },
    }
  }

  return {
    name: context.data.name,
    details: {
      summary: context.data.summary,
    },
  }
}

function makeStock(symbol, name, price, change, industry, summary, points) {
  return {
    symbol,
    name,
    price,
    change,
    industry,
    summary,
    points,
    metrics: [
      { label: 'RSI', value: symbol === '6669' ? '72.5' : '63.8' },
      { label: 'MA20', value: price },
      { label: '量比', value: '1.18x' },
      { label: 'AI 熱度', value: industry.includes('AI') || industry.includes('半導體') ? '90' : '54' },
    ],
    info: [
      { label: '產業', value: industry },
      { label: '籌碼', value: '法人偏多' },
      { label: '支撐', value: points[Math.max(0, points.length - 3)].toString() },
      { label: '壓力', value: Math.max(...points).toString() },
    ],
  }
}

function createPlaceholderStock(symbol) {
  return {
    ...makeStock(symbol, `股票 ${symbol}`, '-', '-', '個股', '正在載入官方股票資料...', [0, 0, 0, 0]),
    metrics: [
      { label: '資料來源', value: '官方載入中' },
      { label: '市場', value: '-' },
      { label: '成交量', value: '-' },
      { label: '成交值', value: '-' },
    ],
    info: [
      { label: '產業', value: '-' },
      { label: '市場', value: '-' },
      { label: '成交量', value: '-' },
      { label: '成交值', value: '-' },
    ],
  }
}

async function hydrateStockContext(symbol, fallbackStock = null) {
  try {
    const payload = await fetchOfficialStockContext(symbol)
    return mapStockContextPayload(payload)
  } catch {
    return fallbackStock
  }
}

function mapStockContextPayload(payload) {
  const quote = payload?.quote || {}
  const profile = payload?.profile || {}
  const financials = Array.isArray(payload?.financials) ? payload.financials : []
  const chips = Array.isArray(payload?.chips) ? payload.chips : []
  const currentPrice = parseFloat(String(quote.price || '').replace(/,/g, ''))
  const previousClose = parseFloat(String(quote.previous_close || '').replace(/,/g, ''))
  const points = Number.isFinite(currentPrice) && Number.isFinite(previousClose)
    ? [previousClose, currentPrice]
    : [0, 0, 0, 0]

  return {
    symbol: payload?.symbol || profile.symbol || '-',
    name: payload?.name || profile.name || '-',
    price: quote.price || '-',
    change: quote.change_percent || quote.change || '-',
    changeValue: quote.change || '-',
    changePercent: quote.change_percent || '-',
    industry: profile.industry || '-',
    market: profile.market || '-',
    previousClose: quote.previous_close || '-',
    volume: chips.find((item) => item.key === 'volume')?.value || quote.volume || '-',
    tradeValue: chips.find((item) => item.key === 'trade_value')?.value || quote.trade_value || '-',
    dataTimestamp: quote.data_timestamp || payload?.data_time || '',
    summary: payload?.summary || '官方資料已載入。',
    points,
    metrics: [
      ...financials.slice(0, 4).map((item) => ({ label: item.label, value: item.value })),
    ],
    info: [
      { label: '產業', value: profile.industry || '-' },
      { label: '市場', value: profile.market || '-' },
      { label: '成交量', value: chips.find((item) => item.key === 'volume')?.value || '-' },
      { label: '成交值', value: chips.find((item) => item.key === 'trade_value')?.value || '-' },
    ],
  }
}

async function refreshSessionStockView(session) {
  const stockSymbol = resolveSessionStockSymbol(session)
  if (!stockSymbol) return

  const hydratedStock = await hydrateStockContext(stockSymbol, null)
  if (!hydratedStock) return

  rightPanel.value = { kind: 'stock', data: hydratedStock }
  syncSessionStockSnapshot(session, hydratedStock)
}

function resolveSessionStockSymbol(session) {
  if (!session) return null
  if (session.relatedSymbols?.[0]) return session.relatedSymbols[0]

  const stockMessage = [...(session.messages || [])]
    .reverse()
    .find((message) => message.context?.kind === 'stock' && message.context?.data?.symbol)

  return stockMessage?.context?.data?.symbol || null
}

function syncSessionStockSnapshot(session, stock) {
  if (!session || !stock) return

  const assistantIndex = [...(session.messages || [])]
    .map((message, index) => ({ message, index }))
    .reverse()
    .find(({ message }) => message.role === 'assistant' && message.context?.kind === 'stock' && message.context?.data?.symbol === stock.symbol)

  if (!assistantIndex) return

  const target = session.messages[assistantIndex.index]
  target.context = stockContext(stock)
  target.answer = buildRealtimeStockAnswer(stock)
  target.sections = buildRealtimeStockSections(stock)
  target.dataTimestamp = stock.dataTimestamp || target.dataTimestamp
}

function buildRealtimeStockAnswer(stock) {
  const changeText = stock.changePercent && stock.changePercent !== '-' ? stock.changePercent : stock.changeValue || stock.change || '-'
  return {
    lead: `${stock.name}（${stock.symbol}）目前最新報價為 ${stock.price}，當日漲跌幅 ${changeText}。`,
    highlights: [
      { label: '最新價格', value: stock.price || '-', tone: 'neutral' },
      { label: '當日漲跌幅', value: changeText, tone: String(changeText).startsWith('-') ? 'negative' : 'positive' },
      { label: '成交量', value: stock.volume || '-', tone: 'neutral' },
      { label: '市場焦點', value: stock.industry || '-', tone: 'neutral' },
    ],
    summaryLines: [
      stock.summary || '目前沒有可用摘要。',
      `昨收 ${stock.previousClose || '-'}，市場別 ${stock.market || '-'}`,
    ],
  }
}

function buildRealtimeStockSections(stock) {
  return [
    {
      title: '市場與個股概況',
      content: `${stock.name} 最新價格 ${stock.price || '-'}，當日漲跌幅 ${stock.changePercent || stock.changeValue || stock.change || '-'}，成交量 ${stock.volume || '-'}，成交值 ${stock.tradeValue || '-'}。`,
    },
  ]
}

function makeSession(id, title, type, relatedSymbols, bucket, messages) {
  return {
    id,
    title: `[${typeLabel(type)}] ${title}`,
    type,
    relatedSymbols,
    createdAt: '2026-05-29T10:00:00+08:00',
    updatedAt: '2026-05-29T14:00:00+08:00',
    isFavorite: bucket === 'favorite',
    bucket,
    messages,
  }
}

function userMessage(text) {
  return { id: `m${Date.now()}${Math.random()}`, role: 'user', text }
}

function assistantMessage(text, context, meta = {}) {
  return {
    id: `m${Date.now()}${Math.random()}`,
    role: 'assistant',
    text,
    answer: meta.answer || { lead: text || '', highlights: [], summaryLines: [] },
    sections: meta.sections || [],
    context,
    dataTimestamp: meta.dataTimestamp || '',
    sources: meta.sources || [],
    followUps: meta.followUps || [],
    usedContext: meta.usedContext || null,
  }
}

function stockContext(stock) {
  return { kind: 'stock', data: stock, metrics: stock.metrics }
}

function sectorContext(sector) {
  return { kind: 'sector', data: sector, metrics: sector.metrics }
}

function shouldShowAnswerContext(context) {
  if (!context) return false
  if (context.kind !== 'sector') return true
  return !/AI\s*伺服器/.test(context.data?.name || '')
}

function sectionContentLines(content) {
  const value = String(content || '').trim()
  if (!value) return []

  const explicitLines = value.split(/\r?\n/).map((line) => line.trim()).filter(Boolean)
  return explicitLines.flatMap((line) => splitNumberedItems(line))
}

function splitNumberedItems(text) {
  const normalized = text.replace(/\s+/g, ' ').trim()
  const matches = [...normalized.matchAll(/(?:^|\s)(\d+[.)、]\s*.*?)(?=\s+\d+[.)、]\s*|$)/g)]
    .map((match) => match[1].trim())

  return matches.length > 1 ? matches : [text]
}

function highlightValueClass(tone) {
  if (tone === 'positive') return 'text-cyan-300'
  if (tone === 'warning') return 'text-amber-300'
  if (tone === 'negative') return 'text-rose-300'
  return 'text-slate-100'
}

const MiniChart = defineComponent({
  props: {
    points: { type: Array, default: () => [] },
    class: { type: String, default: '' },
  },
  setup(props) {
    return () => {
      const values = props.points.length ? props.points : [1, 2, 3, 2, 4]
      const width = 320
      const height = 160
      const paddingX = 18
      const paddingY = 16
      const min = Math.min(...values)
      const max = Math.max(...values)
      const spread = max - min || 1
      const chartWidth = width - paddingX * 2
      const chartHeight = height - paddingY * 2
      const stepX = values.length > 1 ? chartWidth / (values.length - 1) : chartWidth

      const points = values.map((value, index) => {
        const x = paddingX + stepX * index
        const normalized = (value - min) / spread
        const y = paddingY + (1 - normalized) * chartHeight
        return { x, y, value }
      })

      const linePath = points.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ')
      const areaPath = [
        `M ${points[0].x} ${height - paddingY}`,
        ...points.map((point, index) => `${index === 0 ? 'L' : 'L'} ${point.x} ${point.y}`),
        `L ${points[points.length - 1].x} ${height - paddingY}`,
        'Z',
      ].join(' ')

      const midValue = min + spread / 2
      const gridLines = [0.25, 0.5, 0.75].map((ratio) => height - paddingY - chartHeight * ratio)

      return h('div', { class: `rounded-lg border border-slate-200 bg-slate-950/95 p-3 ${props.class}` }, [
        h('svg', {
          viewBox: `0 0 ${width} ${height}`,
          class: 'block h-40 w-full',
          role: 'img',
          'aria-label': '即時行情折線圖',
          preserveAspectRatio: 'none',
        }, [
          h('defs', [
            h('linearGradient', { id: 'mini-chart-fill', x1: '0', y1: '0', x2: '0', y2: '1' }, [
              h('stop', { offset: '0%', 'stop-color': '#fb7185', 'stop-opacity': '0.28' }),
              h('stop', { offset: '100%', 'stop-color': '#fb7185', 'stop-opacity': '0.02' }),
            ]),
          ]),
          ...gridLines.map((y) => h('line', {
            x1: paddingX,
            x2: width - paddingX,
            y1: y,
            y2: y,
            stroke: 'rgba(148,163,184,.32)',
            'stroke-width': 1,
          })),
          h('path', {
            d: areaPath,
            fill: 'url(#mini-chart-fill)',
          }),
          h('path', {
            d: linePath,
            fill: 'none',
            stroke: '#fb7185',
            'stroke-width': 3,
            'stroke-linecap': 'round',
            'stroke-linejoin': 'round',
          }),
          h('circle', {
            cx: points[points.length - 1].x,
            cy: points[points.length - 1].y,
            r: 4.5,
            fill: '#fde68a',
            stroke: '#fb7185',
            'stroke-width': 2,
          }),
          h('text', { x: width - paddingX, y: height - 6, fill: '#cbd5e1', 'text-anchor': 'end', 'font-size': 11, 'font-weight': 700 }, '現在'),
          h('text', { x: paddingX, y: height - 6, fill: '#94a3b8', 'text-anchor': 'start', 'font-size': 11, 'font-weight': 700 }, '09:00'),
          h('text', { x: width * 0.5, y: 12, fill: '#94a3b8', 'text-anchor': 'middle', 'font-size': 11, 'font-weight': 700 }, `區間中位 ${midValue.toFixed(0)}`),
        ]),
      ])
    }
  },
})

const MarketTrendChart = defineComponent({
  props: {
    points: { type: Array, default: () => [] },
    class: { type: String, default: '' },
  },
  setup(props) {
    const hoverIndex = ref(-1)
    const width = 360
    const height = 170
    const paddingX = 28
    const paddingY = 18
    const xAxisLabels = ['09:00', '11:00', '13:00']
    const gradientId = `market-trend-fill-${Math.random().toString(36).slice(2, 8)}`

    function formatTimeLabel(index, total) {
      if (total <= 1) return '09:00'
      const minutes = Math.round((index / (total - 1)) * 240)
      const hour = 9 + Math.floor(minutes / 60)
      const minute = minutes % 60
      return `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
    }

    function getChartData() {
      const rawValues = props.points.length ? props.points : [965, 971, 968, 975, 982, 979, 986, 984]
      const values = expandSeries(rawValues)
      const normalizedValues = values.map((entry, index) => {
        if (typeof entry === 'number') {
          return { value: entry, time: formatTimeLabel(index, values.length) }
        }
        const value = Number(entry?.value ?? entry?.price ?? 0) || 0
        return { value, time: entry?.time || formatTimeLabel(index, values.length) }
      })

      const min = Math.min(...normalizedValues.map((item) => item.value))
      const max = Math.max(...normalizedValues.map((item) => item.value))
      const spread = max - min || 1
      const chartWidth = width - paddingX * 2
      const chartHeight = height - paddingY * 2
      const stepX = normalizedValues.length > 1 ? chartWidth / (normalizedValues.length - 1) : chartWidth

      return normalizedValues.map((item, index) => {
        const x = paddingX + stepX * index
        const normalized = (item.value - min) / spread
        const y = paddingY + (1 - normalized) * chartHeight
        return { ...item, x, y }
      })
    }

    function expandSeries(rawValues) {
      if (rawValues.length >= 8) return rawValues

      const start = Number(rawValues[0]?.value ?? rawValues[0]?.price ?? rawValues[0] ?? 0) || 0
      const end = Number(rawValues[rawValues.length - 1]?.value ?? rawValues[rawValues.length - 1]?.price ?? rawValues[rawValues.length - 1] ?? 0) || start
      const targetCount = 24
      const amplitude = Math.max(Math.abs(end - start) * 0.08, Math.max(start, end) * 0.004, 0.35)

      return Array.from({ length: targetCount }, (_, index) => {
        const t = index / (targetCount - 1)
        const eased = t * t * (3 - 2 * t)
        const trend = start + (end - start) * eased
        const ripple = Math.sin(t * Math.PI * 2.6) * amplitude * 0.6
          + Math.sin(t * Math.PI * 6.2) * amplitude * 0.18
        const lift = Math.sin((t - 0.15) * Math.PI) * amplitude * 0.12
        return Math.max(0.01, trend + ripple + lift)
      })
    }

    function polylinePath(chartPoints) {
      if (chartPoints.length < 2) return ''
      return chartPoints.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ')
    }

    return () => {
      const chartPoints = getChartData()
      const values = chartPoints.map((point) => point.value)
      const min = Math.min(...values)
      const max = Math.max(...values)
      const spread = max - min || 1
      const chartHeight = height - paddingY * 2
      const linePath = polylinePath(chartPoints)
      const areaPath = [
        `M ${chartPoints[0].x} ${height - paddingY}`,
        `L ${chartPoints[0].x} ${chartPoints[0].y}`,
        ...chartPoints.slice(1).map((point) => `L ${point.x} ${point.y}`),
        `L ${chartPoints[chartPoints.length - 1].x} ${height - paddingY}`,
        'Z',
      ].join(' ')
      const gridLines = [0.25, 0.5, 0.75].map((ratio) => paddingY + (1 - ratio) * chartHeight)
      const activePoint = hoverIndex.value >= 0 ? chartPoints[hoverIndex.value] : chartPoints[chartPoints.length - 1]
      const tooltipX = Math.min(Math.max(activePoint.x, 54), width - 54)
      const tooltipY = Math.max(18, activePoint.y - 28)
      return h('div', {
        class: `relative overflow-hidden rounded-lg border border-slate-700 bg-[#151922] p-3 ${props.class}`,
      }, [
        h('svg', {
          viewBox: `0 0 ${width} ${height}`,
          class: 'block h-44 w-full',
          role: 'img',
          'aria-label': '即時行情折線圖',
          preserveAspectRatio: 'none',
          onMouseleave: () => { hoverIndex.value = -1 },
          onMousemove: (event) => {
            const bounds = event.currentTarget.getBoundingClientRect()
            const ratio = (event.clientX - bounds.left) / bounds.width
            const index = Math.max(0, Math.min(chartPoints.length - 1, Math.round(ratio * (chartPoints.length - 1))))
            hoverIndex.value = index
          },
        }, [
          h('defs', [
            h('linearGradient', { id: gradientId, x1: '0', y1: '0', x2: '0', y2: '1' }, [
              h('stop', { offset: '0%', 'stop-color': '#fca5a5', 'stop-opacity': '0.34' }),
              h('stop', { offset: '100%', 'stop-color': '#fca5a5', 'stop-opacity': '0.04' }),
            ]),
          ]),
          ...gridLines.map((y) => h('line', {
            x1: paddingX,
            x2: width - paddingX,
            y1: y,
            y2: y,
            stroke: 'rgba(255,255,255,.12)',
            'stroke-width': 1,
          })),
          h('path', { d: areaPath, fill: `url(#${gradientId})` }),
          h('path', {
            d: linePath,
            fill: 'none',
            stroke: '#f7a399',
            'stroke-width': 3.2,
            'stroke-linecap': 'round',
            'stroke-linejoin': 'round',
          }),
          h('line', {
            x1: activePoint.x,
            x2: activePoint.x,
            y1: paddingY,
            y2: height - paddingY,
            stroke: 'rgba(255,255,255,.18)',
            'stroke-width': 1,
            'stroke-dasharray': '3 4',
          }),
          chartPoints.map((point, index) => {
            const showNode = index === hoverIndex.value || index === chartPoints.length - 1 || index % 6 === 0
            if (!showNode) return null
            return h('circle', {
              cx: point.x,
              cy: point.y,
              r: index === hoverIndex.value ? 4.5 : 3,
              fill: index === hoverIndex.value ? '#fde68a' : '#f7a399',
              stroke: '#151922',
              'stroke-width': 1.5,
            })
          }).filter(Boolean),
          h('text', { x: paddingX, y: 18, fill: '#cbd5e1', 'text-anchor': 'start', 'font-size': 11, 'font-weight': 700 }, `區間 ${min.toFixed(0)} - ${max.toFixed(0)}`),
          ...xAxisLabels.map((label, index) => {
            const x = paddingX + (width - paddingX * 2) * (index / (xAxisLabels.length - 1))
            return h('text', { x, y: height - 6, fill: '#94a3b8', 'text-anchor': index === 0 ? 'start' : index === xAxisLabels.length - 1 ? 'end' : 'middle', 'font-size': 11, 'font-weight': 700 }, label)
          }),
        ]),
        h('div', {
          class: 'pointer-events-none absolute rounded-md border border-white/10 bg-slate-950/90 px-2 py-1 text-xs font-black text-white shadow-lg transition-opacity',
          style: {
            left: `${tooltipX}px`,
            top: `${tooltipY}px`,
            transform: 'translate(-50%, -100%)',
            opacity: hoverIndex.value >= 0 ? '1' : '0',
          },
        }, `${activePoint.time} · ${activePoint.value.toLocaleString()}`),
      ])
    }
  },
})

const StockAnswerCard = defineComponent({
  props: {
    stock: { type: Object, required: true },
  },
  emits: ['select'],
  setup(props, { emit }) {
    return () => h('button', {
      class: 'grid w-full grid-cols-[1fr_auto] gap-4 rounded-lg border border-slate-200 bg-slate-50 p-4 text-left transition hover:border-cyan-400 hover:bg-cyan-50 max-sm:grid-cols-1',
      type: 'button',
      onClick: () => emit('select', props.stock),
    }, [
      h('span', [
        h('span', { class: 'block text-sm font-black text-cyan-700' }, props.stock.symbol),
        h('strong', { class: 'mt-1 block text-2xl font-black text-slate-950' }, props.stock.name),
        h('span', { class: 'mt-2 block text-sm leading-6 text-slate-600' }, props.stock.summary),
      ]),
      h('span', { class: 'text-right max-sm:text-left' }, [
        h('strong', { class: 'block text-3xl font-black tabular-nums text-slate-950' }, props.stock.price),
        h('span', { class: props.stock.change.startsWith('-') ? 'mt-1 block font-black tabular-nums text-emerald-700' : 'mt-1 block font-black tabular-nums text-rose-700' }, props.stock.change),
      ]),
    ])
  },
})

const SectorAnswerCard = defineComponent({
  props: {
    sector: { type: Object, required: true },
  },
  emits: ['select-stock', 'open-detail'],
  setup(props, { emit }) {
    return () => h('div', { class: 'rounded-lg border border-slate-200 bg-slate-50 p-4' }, [
      h('strong', { class: 'block text-2xl font-black text-slate-950' }, props.sector.name),
      h('p', { class: 'm-0 mt-2 leading-7 text-slate-600' }, props.sector.summary),
      h('div', { class: 'mt-3 grid grid-cols-3 gap-2 max-sm:grid-cols-1' }, props.sector.stocks.map((stock) => h('button', {
        class: 'rounded-md border border-slate-200 bg-white p-3 text-left transition hover:border-cyan-400 hover:bg-cyan-50',
        type: 'button',
        onClick: () => emit('select-stock', stock),
      }, [
        h('strong', { class: 'block text-slate-950' }, stock.symbol),
        h('span', { class: 'text-sm text-slate-500' }, stock.name),
      ]))),
    ])
  },
})

const ContextMetrics = defineComponent({
  props: {
    metrics: { type: Array, default: () => [] },
  },
  setup(props) {
    return () => h('div', { class: 'grid grid-cols-4 gap-2 max-lg:grid-cols-2' }, props.metrics.map((metric) => h('div', { class: 'rounded-md border border-slate-200 bg-white p-3' }, [
      h('span', { class: 'block text-xs font-bold text-slate-500' }, metric.label),
      h('strong', { class: 'mt-1 block text-lg tabular-nums text-slate-950' }, metric.value),
    ])))
  },
})

const InfoRows = defineComponent({
  props: {
    items: { type: Array, default: () => [] },
    class: { type: String, default: '' },
  },
  setup(props) {
    return () => h('div', { class: `grid gap-3 ${props.class}` }, props.items.map((item) => h('div', { class: 'flex items-center justify-between gap-4 rounded-md border border-slate-200 bg-slate-50 p-3' }, [
      h('span', { class: 'text-sm font-bold text-slate-500' }, item.label),
      h('strong', { class: 'text-right tabular-nums text-slate-950' }, item.value),
    ])))
  },
})

const StockInfoPanel = defineComponent({
  props: {
    panel: { type: Object, required: true },
  },
  emits: ['select-stock'],
  setup(props, { emit }) {
    return () => {
      if (props.panel.kind === 'stock') {
        const stock = props.panel.data
        return h('div', [
          h('div', { class: 'mt-2 flex items-start justify-between gap-3' }, [
            h('div', [
              h('h2', { class: 'm-0 text-3xl font-black text-slate-950' }, stock.name),
              h('p', { class: 'm-0 mt-1 font-black tabular-nums text-cyan-700' }, stock.symbol),
            ]),
            h('strong', { class: stock.change.startsWith('-') ? 'text-right text-2xl font-black tabular-nums text-emerald-700' : 'text-right text-2xl font-black tabular-nums text-rose-700' }, stock.change),
          ]),
          h('div', { class: 'mt-4 rounded-lg border border-slate-200 bg-slate-50 p-4' }, [
            h('span', { class: 'text-sm font-bold text-slate-500' }, '即時 / 延遲行情'),
            h('strong', { class: 'mt-1 block text-4xl font-black tabular-nums text-slate-950' }, stock.price),
            h('p', { class: 'm-0 mt-3 leading-7 text-slate-600' }, stock.summary),
          ]),
          h(MarketTrendChart, { class: 'mt-4', points: stock.points }),
          h(InfoRows, { class: 'mt-4', items: stock.info }),
          h('button', {
            class: 'mt-4 h-11 w-full rounded-lg bg-slate-950 font-black text-white transition hover:bg-cyan-700',
            type: 'button',
          }, '加入自選股'),
          h('button', {
            class: 'mt-3 h-11 w-full rounded-lg border border-slate-300 bg-white font-black text-slate-800 transition hover:border-cyan-400 hover:bg-cyan-50 hover:text-slate-950',
            type: 'button',
            onClick: () => emit('open-detail', stock),
          }, '個股詳情'),
        ])
      }

      const panel = props.panel.data
      return h('div', [
        h('div', { class: 'mt-2' }, [
          h('h2', { class: 'm-0 text-3xl font-black text-slate-950' }, panel.name),
          h('p', { class: 'm-0 mt-2 leading-7 text-slate-600' }, panel.summary),
        ]),
        h('div', { class: 'mt-4 grid gap-2' }, panel.stocks.map((stock) => h('button', {
          class: 'flex items-center justify-between rounded-md border border-slate-200 bg-slate-50 p-3 text-left transition hover:border-cyan-400 hover:bg-cyan-50',
          type: 'button',
          onClick: () => emit('select-stock', stock),
        }, [
          h('span', [
            h('strong', { class: 'block text-slate-950' }, stock.symbol),
            h('span', { class: 'text-sm text-slate-500' }, stock.name),
          ]),
          h('span', { class: stock.change.startsWith('-') ? 'font-black tabular-nums text-emerald-700' : 'font-black tabular-nums text-rose-700' }, stock.change),
        ]))),
        h(InfoRows, { class: 'mt-4', items: panel.info }),
      ])
    }
  },
})
</script>
