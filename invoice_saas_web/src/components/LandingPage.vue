<script setup>
import { FileText, Sparkles, Shield, Zap, CreditCard, PenTool, ArrowRight, CheckCircle2 } from 'lucide-vue-next'
import heroImg from '../assets/hero.png'

const emit = defineEmits(['start'])

const features = [
  { icon: Zap, title: 'Haraka Sana', desc: 'Tengeneza invoice kwa sekunde chache. Hakuna software ya kusakinisha.' },
  { icon: CreditCard, title: 'Malipo Papo Hapo', desc: 'Unganisha M-Pesa, Tigo Pesa, Airtel Money na kadi za benki.' },
  { icon: PenTool, title: 'Saini ya Kidijitali', desc: 'Mteja wako asaini invoice moja kwa moja kwenye simu au kompyuta.' },
  { icon: Shield, title: 'Salama 100%', desc: 'Data yako inalindwa kwa encryption ya hali ya juu na backups za kila siku.' },
  { icon: FileText, title: 'Templates Nyingi', desc: 'Chagua muundo unaokupendeza: classic, modern, minimal na zaidi.' },
  { icon: Sparkles, title: 'Ripoti za Biashara', desc: 'Fuatilia mauzo, malipo, na madeni ya wateja kwa dashboard moja.' },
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
      <div class="flex items-center gap-3">
        <button class="text-sm font-semibold text-slate-600 hover:text-slate-800 px-4 py-2">Ingia</button>
        <button @click="emit('start')"
          class="px-5 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-sm font-bold shadow-lg shadow-brand-500/30 transition">
          Anza Bure
        </button>
      </div>
    </nav>

    <!-- HERO -->
    <section class="max-w-7xl mx-auto px-6 pt-12 pb-20 grid lg:grid-cols-2 gap-12 items-center">
      <div>
        <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-brand-100 text-brand-700 text-xs font-bold mb-6">
          <Sparkles class="w-4 h-4" /> Mfumo wa Kisasa wa Invoice
        </div>
        <h1 class="text-4xl md:text-5xl font-extrabold text-slate-900 leading-tight mb-5">
          Tengeneza Invoice<br />
          <span class="bg-gradient-to-r from-brand-600 to-purple-600 bg-clip-text text-transparent">
            Kwa Haraka na Ufanisi
          </span>
        </h1>
        <p class="text-slate-600 text-lg mb-8 leading-relaxed">
          Simamia biashara yako kwa mfumo mmoja. Tengeneza invoice, pokea malipo,
          na fuatilia mapato yako — kila kitu mahali pamoja.
        </p>
        <div class="flex flex-wrap gap-3">
          <button @click="emit('start')" class="btn-primary text-base px-8 py-4">
            Anza Sasa <ArrowRight class="w-5 h-5" />
          </button>
          <button class="btn-secondary text-base px-8 py-4">
            Tazama Demo
          </button>
        </div>
        <div class="flex items-center gap-6 mt-8 text-xs text-slate-500">
          <span class="flex items-center gap-1.5"><CheckCircle2 class="w-4 h-4 text-emerald-500" /> Bure kuanza</span>
          <span class="flex items-center gap-1.5"><CheckCircle2 class="w-4 h-4 text-emerald-500" /> Hakuna kadi</span>
          <span class="flex items-center gap-1.5"><CheckCircle2 class="w-4 h-4 text-emerald-500" /> Msaada 24/7</span>
        </div>
      </div>
      <div class="relative">
        <div class="absolute inset-0 bg-gradient-to-tr from-brand-500/20 to-purple-500/20 rounded-3xl blur-3xl"></div>
        <img :src="heroImg" alt="InvoicePro Dashboard"
          class="relative rounded-2xl shadow-2xl border border-white/50" />
      </div>
    </section>

    <!-- FEATURES -->
    <section class="max-w-7xl mx-auto px-6 py-20">
      <div class="text-center mb-14">
        <h2 class="text-3xl md:text-4xl font-extrabold text-slate-900 mb-3">Kila Kitu Unachohitaji</h2>
        <p class="text-slate-600 max-w-2xl mx-auto">
          Mfumo kamili uliotengenezwa kwa biashara za Tanzania na Afrika Mashariki.
        </p>
      </div>
      <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="(f, i) in features" :key="i"
          class="card p-6 hover:shadow-xl hover:-translate-y-1 transition-all duration-300">
          <div class="w-12 h-12 rounded-xl bg-brand-50 flex items-center justify-center mb-4">
            <component :is="f.icon" class="w-6 h-6 text-brand-600" />
          </div>
          <h3 class="font-bold text-slate-800 mb-2">{{ f.title }}</h3>
          <p class="text-sm text-slate-600 leading-relaxed">{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="max-w-5xl mx-auto px-6 pb-20">
      <div class="rounded-3xl bg-gradient-to-br from-brand-600 to-purple-600 p-10 md:p-14 text-center shadow-2xl shadow-brand-500/40">
        <h2 class="text-3xl md:text-4xl font-extrabold text-white mb-4">Tayari Kuanza?</h2>
        <p class="text-brand-100 mb-8 max-w-xl mx-auto">
          Jiunge na maelfu ya wafanyabiashara wanaotumia InvoicePro kila siku.
        </p>
        <button @click="emit('start')"
          class="px-8 py-4 rounded-xl bg-white text-brand-600 font-bold hover:bg-brand-50 transition shadow-lg inline-flex items-center gap-2">
          Tengeneza Invoice Yako ya Kwanza <ArrowRight class="w-5 h-5" />
        </button>
      </div>
    </section>

    <footer class="border-t border-slate-200 py-8 text-center text-sm text-slate-500">
      © {{ new Date().getFullYear() }} InvoicePro. Haki zote zimehifadhiwa.
    </footer>
  </div>
</template>