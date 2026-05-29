<template>
  <section class="mx-auto grid min-h-[390px] w-[min(1180px,calc(100%_-_32px))] grid-cols-[minmax(0,1fr)_minmax(360px,520px)] items-end gap-9 py-12 text-white max-lg:grid-cols-1 max-sm:min-h-0 max-sm:pt-7">
    <div>
      <p class="m-0 text-[13px] font-extrabold uppercase text-cyan-300">今日市場雷達</p>
      <h1 class="my-4 max-w-[720px] text-[clamp(40px,5vw,68px)] font-black leading-[1.08]">
        開盤、資金、題材與風險，一次問 AI。
      </h1>
      <p class="m-0 max-w-[610px] text-lg leading-8 text-slate-200/80">
        輸入股票代號、名稱，或直接問自然語言問題，系統會帶你進入 AI 對話並建立分析脈絡。
      </p>
    </div>

    <form class="rounded-lg border border-cyan-100/30 bg-slate-950/70 p-5 text-slate-100 shadow-2xl shadow-black/30 backdrop-blur-xl" @submit.prevent="submitSearch">
      <label class="mb-3 block font-extrabold" for="market-search">主搜尋</label>
      <div class="grid grid-cols-[minmax(0,1fr)_92px] gap-2.5 max-sm:grid-cols-1">
        <input
          id="market-search"
          v-model.trim="localSearchText"
          class="min-h-12 w-full rounded-lg border border-cyan-100/20 bg-white/10 px-3.5 text-slate-100 outline-none placeholder:text-slate-300/45 focus:border-cyan-300 focus:ring-4 focus:ring-cyan-300/15"
          type="search"
          placeholder="輸入 2330、台積電，或「最近 AI 類股還能追嗎？」"
        />
        <button class="min-h-12 rounded-lg bg-cyan-300 px-4 font-extrabold text-slate-950 transition hover:bg-cyan-200" type="submit">
          問 AI
        </button>
      </div>
      <div class="mt-3.5 flex flex-wrap gap-2">
        <button
          v-for="prompt in prompts"
          :key="prompt"
          class="min-h-9 rounded-lg border border-cyan-100/20 bg-white/5 px-3 text-slate-100/85 transition hover:border-cyan-200/35 hover:bg-cyan-300/10"
          type="button"
          @click="$emit('search', prompt)"
        >
          {{ prompt }}
        </button>
      </div>
    </form>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  prompts: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['update:modelValue', 'search'])
const localSearchText = ref(props.modelValue)

watch(localSearchText, (value) => emit('update:modelValue', value))
watch(
  () => props.modelValue,
  (value) => {
    localSearchText.value = value
  }
)

function submitSearch() {
  emit('search', localSearchText.value)
}
</script>
