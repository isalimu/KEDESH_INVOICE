<script setup>
import { FileText, ArrowRight, Sparkles, ArrowLeft } from 'lucide-vue-next'

const emit = defineEmits(['select', 'back'])

const templates = [
  {
    id: 'ledger',
    name: 'Ledger',
    tagline: 'Professional • Corporate',
    desc: 'Muundo wa kisasa wenye border nyeusi juu. Bora kwa kampuni za ushauri na huduma.',
    badge: 'Maarufu',
    badgeColor: 'bg-amber-100 text-amber-700',
    previewClass: 'bg-white border-t-[6px] border-slate-900',
  },
  {
    id: 'formal',
    name: 'Formal',
    tagline: 'Classic • Serif',
    desc: 'Muundo wa kawaida wenye font ya serif. Bora kwa taasisi na kampuni za kisheria.',
    badge: 'Classic',
    badgeColor: 'bg-slate-100 text-slate-700',
    previewClass: 'bg-white border border-stone-400 font-serif',
  },
  {
    id: 'classic',
    name: 'Classic',
    tagline: 'Minimal • Clean',
    desc: 'Muundo rahisi na safi. Bora kwa wafanyabiashara wadogo na freelance.',
    badge: 'Rahisi',
    badgeColor: 'bg-emerald-100 text-emerald-700',
    previewClass: 'bg-white border border-slate-200',
  },
]
</script>

<template>
  <div class="min-h-screen bg-gradient-to-b from-white via-brand-50/30 to-slate-50">
    <!-- NAV -->
    <nav class="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-brand-600 to-brand-500
                    flex items-center justify-center shadow-lg shadow-brand-500/30">
          <FileText class="w-6 h-6 text-white" />
        </div>
        <span class="text-xl font-bold text-slate-800">InvoicePro</span>
      </div>
      <button @click="emit('back')"
        class="text-sm font-semibold text-slate-600 hover:text-slate-800 px-4 py-2 flex items-center gap-1.5">
        <ArrowLeft class="w-4 h-4" /> Rudi Nyumbani
      </button>
    </nav>

    <!-- HEADER -->
    <section class="max-w-5xl mx-auto px-6 pt-6 pb-8 text-center">
      <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-brand-100 text-brand-700 text-xs font-bold mb-5">
        <Sparkles class="w-4 h-4" /> Hatua ya 1 kati ya 3
      </div>
      <h1 class="text-4xl md:text-5xl font-extrabold text-slate-900 mb-4">
        Chagua Muundo wa<br />
        <span class="bg-gradient-to-r from-brand-600 to-purple-600 bg-clip-text text-transparent">
          Invoice Yako
        </span>
      </h1>
      <p class="text-slate-600 text-lg max-w-2xl mx-auto">
        Chagua template inayokupendeza. Utaweza kuibadilisha baadaye.
      </p>
    </section>

    <!-- GRID -->
    <section class="max-w-6xl mx-auto px-6 pb-20">
      <div class="grid md:grid-cols-3 gap-6">
        <div v-for="tpl in templates" :key="tpl.id"
          class="card p-6 hover:shadow-2xl hover:-translate-y-2 transition-all duration-300 cursor-pointer group relative overflow-hidden"
          @click="emit('select', tpl.id)">

          <div class="absolute top-4 right-4">
            <span :class="['px-3 py-1 rounded-full text-[10px] font-bold uppercase', tpl.badgeColor]">
              {{ tpl.badge }}
            </span>
          </div>

          <!-- Mini Preview -->
          <div class="rounded-xl p-4 mb-5 aspect-[210/297] flex flex-col shadow-inner"
            :class="tpl.previewClass">
            <div class="flex justify-between items-start mb-2">
              <div class="space-y-1">
                <div class="h-2 w-16 bg-slate-800 rounded"></div>
                <div class="h-1 w-12 bg-slate-400 rounded"></div>
                <div class="h-1 w-10 bg-slate-400 rounded"></div>
              </div>
              <div class="h-3 w-12 bg-slate-900 rounded"></div>
            </div>
            <div class="h-px bg-slate-300 mb-2"></div>
            <div class="flex justify-between mb-2">
              <div class="space-y-0.5">
                <div class="h-1 w-10 bg-slate-400 rounded"></div>
                <div class="h-1 w-10 bg-slate-400 rounded"></div>
              </div>
              <div class="space-y-0.5">
                <div class="h-1 w-12 bg-slate-400 rounded"></div>
                <div class="h-1 w-12 bg-slate-400 rounded"></div>
              </div>
            </div>
            <div class="bg-slate-900 h-3 rounded-sm mb-1"></div>
            <div class="space-y-0.5 flex-1">
              <div class="flex gap-1"><div class="h-1 w-4 bg-slate-300 rounded"></div><div class="h-1 flex-1 bg-slate-300 rounded"></div><div class="h-1 w-6 bg-slate-300 rounded"></div></div>
              <div class="flex gap-1"><div class="h-1 w-4 bg-slate-300 rounded"></div><div class="h-1 flex-1 bg-slate-300 rounded"></div><div class="h-1 w-6 bg-slate-300 rounded"></div></div>
              <div class="flex gap-1"><div class="h-1 w-4 bg-slate-300 rounded"></div><div class="h-1 flex-1 bg-slate-300 rounded"></div><div class="h-1 w-6 bg-slate-300 rounded"></div></div>
              <div class="flex gap-1"><div class="h-1 w-4 bg-slate-300 rounded"></div><div class="h-1 flex-1 bg-slate-300 rounded"></div><div class="h-1 w-6 bg-slate-300 rounded"></div></div>
            </div>
            <div class="mt-2 space-y-0.5 text-right">
              <div class="h-1 w-16 bg-slate-400 rounded ml-auto"></div>
              <div class="h-1 w-12 bg-slate-400 rounded ml-auto"></div>
              <div class="h-1.5 w-20 bg-slate-900 rounded ml-auto"></div>
            </div>
            <div class="mt-2 flex justify-end">
              <div class="w-6 h-6 rounded-full border-2 border-blue-600 opacity-70"></div>
            </div>
          </div>

          <div class="mb-4">
            <h3 class="text-lg font-bold text-slate-800">{{ tpl.name }}</h3>
            <p class="text-xs text-brand-600 font-semibold mb-1">{{ tpl.tagline }}</p>
            <p class="text-xs text-slate-500 leading-relaxed">{{ tpl.desc }}</p>
          </div>

          <button class="w-full py-2.5 rounded-xl bg-slate-100 group-hover:bg-brand-600
                         text-slate-700 group-hover:text-white font-semibold text-sm
                         transition-all flex items-center justify-center gap-2">
            Chagua <ArrowRight class="w-4 h-4 group-hover:translate-x-1 transition" />
          </button>
        </div>
      </div>
    </section>
  </div>
</template>