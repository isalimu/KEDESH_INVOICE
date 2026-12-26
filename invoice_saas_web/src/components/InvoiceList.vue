<script setup>
import { computed } from 'vue'
import { Plus, Edit3, Trash2, FileText, CreditCard, PenTool } from 'lucide-vue-next'

const props = defineProps({
  invoices: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  totalPaid: { type: Number, default: 0 },
  totalPending: { type: Number, default: 0 },
})
const emit = defineEmits(['edit', 'delete', 'create', 'pay', 'sign'])

const fmt = (n) => new Intl.NumberFormat('en-TZ').format(Math.round(n || 0))
const statusColors = {
  draft: 'bg-slate-100 text-slate-600',
  sent: 'bg-blue-100 text-blue-700',
  paid: 'bg-emerald-100 text-emerald-700',
  overdue: 'bg-red-100 text-red-700',
}

const paidSum = computed(() => props.totalPaid)
const pendingSum = computed(() => props.totalPending)
</script>

<template>
  <div class="space-y-6">
    <!-- Stats -->
    <div class="grid md:grid-cols-3 gap-4">
      <div class="card p-5">
        <p class="text-xs text-slate-500 font-semibold mb-1">JUMLA YA INVOICE</p>
        <p class="text-3xl font-extrabold text-slate-800">{{ invoices.length }}</p>
      </div>
      <div class="card p-5">
        <p class="text-xs text-slate-500 font-semibold mb-1">ZILIZOLIPWA</p>
        <p class="text-2xl font-extrabold text-emerald-600">TSh {{ fmt(paidSum) }}</p>
      </div>
      <div class="card p-5">
        <p class="text-xs text-slate-500 font-semibold mb-1">ZINAZOSUBIRI</p>
        <p class="text-2xl font-extrabold text-amber-600">TSh {{ fmt(pendingSum) }}</p>
      </div>
    </div>

    <!-- Header -->
    <div class="flex items-center justify-between">
      <h2 class="text-lg font-bold text-slate-800">Historia ya Invoice</h2>
      <button @click="emit('create')" class="btn-primary">
        <Plus class="w-4 h-4" /> Mpya
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="card p-12 text-center text-slate-500">
      Inapakia...
    </div>

    <!-- Empty -->
    <div v-else-if="!invoices.length" class="card p-12 text-center">
      <div class="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center mx-auto mb-4">
        <FileText class="w-8 h-8 text-slate-400" />
      </div>
      <h3 class="text-lg font-bold text-slate-700 mb-1">Hakuna Invoice Bado</h3>
      <p class="text-sm text-slate-500 mb-5">Anza kutengeneza invoice yako ya kwanza</p>
      <button @click="emit('create')" class="btn-primary mx-auto">
        <Plus class="w-4 h-4" /> Tengeneza Sasa
      </button>
    </div>

    <!-- List -->
    <div v-else class="space-y-3">
      <div v-for="inv in invoices" :key="inv.id"
        class="card p-4 hover:shadow-lg transition-all flex items-center gap-4 group">
        <div class="w-12 h-12 rounded-xl bg-brand-50 flex items-center justify-center flex-shrink-0">
          <FileText class="w-6 h-6 text-brand-600" />
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-1">
            <p class="font-bold text-slate-800">{{ inv.number }}</p>
            <span :class="['px-2 py-0.5 rounded-full text-[10px] font-bold uppercase', statusColors[inv.status] || statusColors.draft]">
              {{ inv.status }}
            </span>
          </div>
          <p class="text-xs text-slate-500 truncate">
            {{ inv.to?.name || inv.customer_name || 'Mteja' }} • {{ inv.date }}
          </p>
        </div>
        <div class="text-right hidden sm:block">
          <p class="font-extrabold text-slate-800">{{ inv.currency }} {{ fmt(inv.total) }}</p>
        </div>
        <div class="flex gap-1">
          <button @click="emit('pay', inv)" title="Lipa"
            class="p-2 rounded-lg hover:bg-emerald-50 text-slate-500 hover:text-emerald-600 transition">
            <CreditCard class="w-4 h-4" />
          </button>
          <button @click="emit('sign', inv)" title="Saini"
            class="p-2 rounded-lg hover:bg-purple-50 text-slate-500 hover:text-purple-600 transition">
            <PenTool class="w-4 h-4" />
          </button>
          <button @click="emit('edit', inv)" title="Hariri"
            class="p-2 rounded-lg hover:bg-brand-50 text-slate-500 hover:text-brand-600 transition">
            <Edit3 class="w-4 h-4" />
          </button>
          <button @click="emit('delete', inv.id)" title="Futa"
            class="p-2 rounded-lg hover:bg-red-50 text-slate-500 hover:text-red-600 transition">
            <Trash2 class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>