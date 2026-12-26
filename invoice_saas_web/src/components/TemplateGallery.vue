<script setup>
import { FileText, ArrowRight, Sparkles, ArrowLeft } from 'lucide-vue-next'

const emit = defineEmits(['select', 'back'])

const templates = [
  { id: 'emerald', name: 'FinTech Emerald', tagline: 'Green • Modern', desc: 'Rangi ya kijani, bora kwa fintech na startups.', badge: 'Maarufu', badgeColor: 'bg-emerald-100 text-emerald-700', accent: '#059669', bg: 'bg-white border-t-[6px] border-emerald-600' },
  { id: 'corporate', name: 'Navy Corporate', tagline: 'Blue • Formal', desc: 'Rangi ya bluu, bora kwa kampuni za ushauri.', badge: 'Classic', badgeColor: 'bg-blue-100 text-blue-700', accent: '#1e3a8a', bg: 'bg-white border-t-[6px] border-blue-900' },
  { id: 'minimal', name: 'Clean Minimal', tagline: 'Black & White', desc: 'Safi na rahisi. Bora kwa freelance.', badge: 'Rahisi', badgeColor: 'bg-slate-100 text-slate-700', accent: '#111827', bg: 'bg-white border border-slate-300' },
  { id: 'royal_gold', name: 'Royal Gold', tagline: 'Gold • Luxury', desc: 'Rangi ya dhahabu, bora kwa luxury brands.', badge: 'Luxury', badgeColor: 'bg-amber-100 text-amber-700', accent: '#b45309', bg: 'bg-white border-t-[6px] border-amber-600' },
  { id: 'sunset_coral', name: 'Coral Creative', tagline: 'Coral • Creative', desc: 'Rangi ya coral, bora kwa creatives.', badge: 'Creative', badgeColor: 'bg-rose-100 text-rose-700', accent: '#e11d48', bg: 'bg-white border-t-[6px] border-rose-500' },
  { id: 'ocean_teal', name: 'Ocean Teal', tagline: 'Teal • Fresh', desc: 'Rangi ya teal, bora kwa huduma za maji.', badge: 'Fresh', badgeColor: 'bg-teal-100 text-teal-700', accent: '#0d9488', bg: 'bg-white border-t-[6px] border-teal-600' },
  { id: 'crimson_bold', name: 'Crimson Executive', tagline: 'Red • Executive', desc: 'Rangi nyekundu, bora kwa executives.', badge: 'Executive', badgeColor: 'bg-red-100 text-red-700', accent: '#b91c1c', bg: 'bg-white border-t-[6px] border-red-700' },
  { id: 'forest_botanical', name: 'Botanical Sage', tagline: 'Sage • Natural', desc: 'Rangi ya kijani asili, bora kwa wellness.', badge: 'Natural', badgeColor: 'bg-green-100 text-green-700', accent: '#15803d', bg: 'bg-white border-t-[6px] border-green-700' },
  { id: 'indigo_saas', name: 'Indigo Cloud', tagline: 'Indigo • SaaS', desc: 'Rangi ya indigo, bora kwa SaaS.', badge: 'SaaS', badgeColor: 'bg-indigo-100 text-indigo-700', accent: '#4338ca', bg: 'bg-white border-t-[6px] border-indigo-700' },
  { id: 'monochrome_pro', name: 'Monochrome Ledger', tagline: 'Black • Ledger', desc: 'Muundo wa ledger nyeusi. Bora kwa accounting.', badge: 'Ledger', badgeColor: 'bg-slate-100 text-slate-700', accent: '#0f172a', bg: 'bg-white border-t-[6px] border-slate-900' },
]
</script>

<template>
  <div class="min-h-screen bg-gradient-to-b from-white via-brand-50/30 to-slate-50">
    <nav class="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-brand-600 to-brand-500 flex items-center justify-center shadow-lg shadow-brand-500/30">
          <FileText class="w-6 h-6 text-white" />
        </div>
        <span class="text-xl font-bold text-slate-800">InvoicePro</span>
      </div>
      <button @click="emit('back')" class="text-sm font-semibold text-slate-600 hover:text-slate-800 px-4 py-2 flex items-center gap-1.5">
        <ArrowLeft class="w-4 h-4" /> Rudi Nyumbani
      </button>
    </nav>

    <section class="max-w-5xl mx-auto px-6 pt-6 pb-8 text-center">
      <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-brand-100 text-brand-700 text-xs font-bold mb-5">
        <Sparkles class="w-4 h-4" /> Hatua ya 1 kati ya 3
      </div>
      <h1 class="text-4xl md:text-5xl font-extrabold text-slate-900 mb-4">
        Chagua Muundo wa<br />
        <span class="bg-gradient-to-r from-brand-600 to-purple-600 bg-clip-text text-transparent">Invoice Yako</span>
      </h1>
      <p class="text-slate-600 text-lg max-w-2xl mx-auto">Chagua template inayokupendeza. Utaweza kuibadilisha baadaye.</p>
    </section>

    <section class="max-w-7xl mx-auto px-6 pb-20">
      <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
        <div v-for="tpl in templates" :key="tpl.id"
          class="card p-4 hover:shadow-2xl hover:-translate-y-1 transition-all duration-300 cursor-pointer group relative overflow-hidden"
          @click="emit('select', tpl.id)">

          <div class="absolute top-2 right-2 z-10">
            <span :class="['px-2 py-0.5 rounded-full text-[9px] font-bold uppercase', tpl.badgeColor]">{{ tpl.badge }}</span>
          </div>

          <!-- Mini Invoice Preview -->
          <div class="rounded-lg p-3 mb-3 aspect-[210/297] flex flex-col shadow-inner overflow-hidden" :class="tpl.bg">
            <div class="flex justify-between items-start gap-1 pb-1 border-b-2" :style="{ borderColor: tpl.accent }">
              <div class="text-[5px] leading-tight">
                <p class="font-extrabold uppercase" :style="{ color: tpl.accent }">KAMPUNI YAKO</p>
                <p class="text-slate-500">Dar Es Salaam</p>
              </div>
              <p class="text-[9px] font-extrabold tracking-[0.1em]" :style="{ color: tpl.accent }">INVOICE</p>
            </div>
            <div class="grid grid-cols-2 gap-1 mt-1 text-[4.5px]">
              <div class="space-y-0.5">
                <p class="font-bold text-slate-700">INV-2026-001</p>
                <p class="text-slate-500">Due: 28 Jul</p>
              </div>
              <div class="text-right">
                <p class="text-slate-500">KEDESH LTD</p>
                <p class="text-slate-500">DODOMA</p>
              </div>
            </div>
            <div class="mt-1.5 rounded-sm h-2.5 flex items-center text-[4px] font-bold text-white" :style="{ backgroundColor: tpl.accent }">
              <span class="w-1/5 text-center">QTY</span>
              <span class="w-3/5 text-left">DESCRIPTION</span>
              <span class="w-1/5 text-right pr-1">AMT</span>
            </div>
            <div class="flex-1 mt-1 space-y-0.5">
              <div class="flex text-[4.5px] border-b border-slate-200 pb-0.5">
                <span class="w-1/5 text-center text-slate-700">2</span>
                <span class="w-3/5 text-left text-slate-700">TRA return</span>
                <span class="w-1/5 text-right font-bold text-slate-700">120,000</span>
              </div>
              <div class="flex text-[4.5px] border-b border-slate-200 pb-0.5">
                <span class="w-1/5 text-center text-slate-700">1</span>
                <span class="w-3/5 text-left text-slate-700">Ushauri</span>
                <span class="w-1/5 text-right font-bold text-slate-700">50,000</span>
              </div>
              <div class="flex text-[4.5px] border-b border-slate-200 pb-0.5"><span class="w-1/5"></span><span class="w-3/5"></span><span class="w-1/5"></span></div>
              <div class="flex text-[4.5px] border-b border-slate-200 pb-0.5"><span class="w-1/5"></span><span class="w-3/5"></span><span class="w-1/5"></span></div>
            </div>
            <div class="mt-1.5 text-right text-[4.5px] space-y-0.5">
              <p class="text-slate-600">SUBTOTAL: <span class="font-bold">170,000</span></p>
              <p class="text-slate-600">TAX: <span class="font-bold">0</span></p>
              <p class="font-extrabold text-[6px]" :style="{ color: tpl.accent }">TOTAL: 170,000</p>
            </div>
            <div class="mt-2 relative h-[20px]">
              <div class="absolute left-0 bottom-0 w-3/5">
                <div class="h-[8px] flex items-end"><svg viewBox="0 0 100 30" class="h-full w-auto opacity-80"><path d="M5,25 Q20,5 35,20 T65,15 T95,22" stroke="#1e3a8a" stroke-width="2" fill="none" stroke-linecap="round"/></svg></div>
                <div class="border-t border-dotted border-slate-900 pt-0.5"><p class="text-[3.5px] font-bold text-slate-800">CEO Signature</p></div>
              </div>
              <div class="absolute right-0 -top-1 w-[16px] h-[16px] rounded-full border-2 flex items-center justify-center rotate-[-10deg]" :style="{ borderColor: tpl.accent }">
                <div class="text-center"><p class="text-[3.5px] font-extrabold" :style="{ color: tpl.accent }">LK</p><p class="text-[2.5px] text-red-600 font-bold">21 JUL</p></div>
              </div>
            </div>
          </div>

          <div class="mb-2">
            <h3 class="text-xs font-bold text-slate-800 truncate">{{ tpl.name }}</h3>
            <p class="text-[10px] text-brand-600 font-semibold">{{ tpl.tagline }}</p>
          </div>
          <button class="w-full py-1.5 rounded-lg bg-slate-100 group-hover:bg-brand-600 text-slate-700 group-hover:text-white font-semibold text-[10px] transition-all flex items-center justify-center gap-1">
            Chagua <ArrowRight class="w-3 h-3 group-hover:translate-x-0.5 transition" />
          </button>
        </div>
      </div>
    </section>
  </div>
</template>