<script setup>
import { computed, ref } from 'vue'
import { Download, Printer, CreditCard, PenTool, Smartphone } from 'lucide-vue-next'
import html2pdf from 'html2pdf.js'
import { invoiceService } from '../services/invoiceService'

const props = defineProps({
  invoice: { type: Object, default: () => ({}) },
  template: { type: String, default: 'classic' },
})
const emit = defineEmits(['pay', 'sign', 'mobile-sign'])

const previewRef = ref(null)
const inv = computed(() => props.invoice || {})
const fmt = (n) => new Intl.NumberFormat('en-TZ').format(Math.round(n || 0))

const subtotal = computed(() =>
  (inv.value.items || []).reduce((s, it) => s + Number(it.qty || 0) * Number(it.price || 0), 0)
)
const taxTotal = computed(() =>
  (inv.value.items || []).reduce((s, it) => {
    const sub = Number(it.qty || 0) * Number(it.price || 0)
    return s + sub * (Number(it.tax || 0) / 100)
  }, 0)
)
const total = computed(() =>
  inv.value.total != null ? Number(inv.value.total) : subtotal.value + taxTotal.value
)

const statusColors = {
  draft: 'bg-slate-100 text-slate-600',
  sent: 'bg-blue-100 text-blue-700',
  paid: 'bg-emerald-100 text-emerald-700',
  overdue: 'bg-red-100 text-red-700',
}

async function downloadPDF() {
  if (inv.value.id) {
    try {
      const blob = await invoiceService.downloadPdf(inv.value.id)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${inv.value.number || 'invoice'}.pdf`
      a.click()
      URL.revokeObjectURL(url)
      return
    } catch (e) {
      console.warn('Backend PDF imeshindwa, natumia html2pdf:', e)
    }
  }
  if (!previewRef.value) return
  await html2pdf().set({
    margin: 0,
    filename: `${inv.value.number || 'invoice'}.pdf`,
    image: { type: 'jpeg', quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' },
  }).from(previewRef.value).save()
}

function print() {
  window.print()
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-3 px-2">
      <h3 class="text-sm font-bold text-slate-700">Onyesho la Invoice</h3>
      <div class="flex gap-2">
        <button @click="emit('pay', inv)" title="Lipa"
          class="p-2 rounded-lg bg-emerald-50 hover:bg-emerald-100 transition text-emerald-600">
          <CreditCard class="w-4 h-4" />
        </button>
        <button @click="emit('sign', inv)" title="Saini"
          class="p-2 rounded-lg bg-purple-50 hover:bg-purple-100 transition text-purple-600">
          <PenTool class="w-4 h-4" />
        </button>
        <button @click="emit('mobile-sign', inv)" title="Saini kwa simu"
          class="p-2 rounded-lg bg-blue-50 hover:bg-blue-100 transition text-blue-600">
          <Smartphone class="w-4 h-4" />
        </button>
        <button @click="print" title="Chapisha"
          class="p-2 rounded-lg bg-slate-100 hover:bg-slate-200 transition text-slate-600">
          <Printer class="w-4 h-4" />
        </button>
        <button @click="downloadPDF" title="Pakua PDF"
          class="p-2 rounded-lg bg-brand-600 hover:bg-brand-700 transition text-white">
          <Download class="w-4 h-4" />
        </button>
      </div>
    </div>

    <div ref="previewRef" class="bg-white rounded-xl p-8 border border-slate-100 text-sm shadow-sm">
      <!-- Header -->
      <div class="flex justify-between items-start mb-8">
        <div>
          <h1 class="text-3xl font-extrabold text-slate-800 tracking-tight">INVOICE</h1>
          <p class="text-slate-500 text-xs mt-1">{{ inv.number }}</p>
        </div>
        <div class="text-right">
          <span :class="['px-3 py-1 rounded-full text-xs font-bold uppercase', statusColors[inv.status] || statusColors.draft]">
            {{ inv.status || 'draft' }}
          </span>
          <p class="text-xs text-slate-500 mt-2">Tarehe: <span class="font-semibold text-slate-700">{{ inv.date }}</span></p>
          <p class="text-xs text-slate-500">Malipo: <span class="font-semibold text-slate-700">{{ inv.dueDate || inv.due_date }}</span></p>
        </div>
      </div>

      <!-- From / To -->
      <div class="grid grid-cols-2 gap-6 mb-8">
        <div>
          <p class="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Kutoka</p>
          <p class="font-bold text-slate-800">{{ inv.from?.name || '—' }}</p>
          <p class="text-slate-500 text-xs">{{ inv.from?.email }}</p>
          <p class="text-slate-500 text-xs">{{ inv.from?.phone }}</p>
          <p class="text-slate-500 text-xs whitespace-pre-line">{{ inv.from?.address }}</p>
        </div>
        <div class="text-right">
          <p class="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Kwa</p>
          <p class="font-bold text-slate-800">{{ inv.to?.name || '—' }}</p>
          <p class="text-slate-500 text-xs">{{ inv.to?.email }}</p>
          <p class="text-slate-500 text-xs">{{ inv.to?.phone }}</p>
          <p class="text-slate-500 text-xs whitespace-pre-line">{{ inv.to?.address }}</p>
        </div>
      </div>

      <!-- Items -->
      <div class="rounded-lg overflow-hidden border border-slate-200 mb-6">
        <table class="w-full text-xs">
          <thead class="bg-slate-50">
            <tr>
              <th class="text-left px-3 py-2.5 font-bold text-slate-700">Maelezo</th>
              <th class="text-center px-3 py-2.5 font-bold text-slate-700 w-14">Idadi</th>
              <th class="text-right px-3 py-2.5 font-bold text-slate-700 w-24">Bei</th>
              <th class="text-right px-3 py-2.5 font-bold text-slate-700 w-16">Kodi</th>
              <th class="text-right px-3 py-2.5 font-bold text-slate-700 w-28">Jumla</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(it, i) in inv.items" :key="i" class="border-t border-slate-100">
              <td class="px-3 py-2.5 text-slate-700">{{ it.description || '—' }}</td>
              <td class="px-3 py-2.5 text-center text-slate-600">{{ it.qty }}</td>
              <td class="px-3 py-2.5 text-right text-slate-600">{{ fmt(it.price) }}</td>
              <td class="px-3 py-2.5 text-right text-slate-600">{{ it.tax }}%</td>
              <td class="px-3 py-2.5 text-right font-semibold text-slate-800">
                {{ fmt((Number(it.qty) || 0) * (Number(it.price) || 0) * (1 + (Number(it.tax) || 0) / 100)) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Totals -->
      <div class="flex justify-end mb-8">
        <div class="w-64 space-y-1.5 text-xs">
          <div class="flex justify-between">
            <span class="text-slate-500">Jumla Ndogo</span>
            <span class="text-slate-700 font-semibold">{{ inv.currency }} {{ fmt(subtotal) }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-slate-500">Kodi</span>
            <span class="text-slate-700 font-semibold">{{ inv.currency }} {{ fmt(taxTotal) }}</span>
          </div>
          <div class="h-px bg-slate-200 my-2"></div>
          <div class="flex justify-between text-base">
            <span class="font-bold text-slate-800">JUMLA</span>
            <span class="font-extrabold text-brand-600">{{ inv.currency }} {{ fmt(total) }}</span>
          </div>
        </div>
      </div>

      <!-- Signature -->
      <div v-if="inv.signature" class="mb-6 pt-4 border-t border-slate-100">
        <p class="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-2">Saini</p>
        <img :src="inv.signature" alt="Saini" class="h-16 object-contain" />
      </div>

      <!-- Notes -->
      <div v-if="inv.notes" class="pt-4 border-t border-slate-100">
        <p class="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-1">Maelezo</p>
        <p class="text-xs text-slate-600 whitespace-pre-line">{{ inv.notes }}</p>
      </div>

      <div class="mt-8 pt-6 border-t border-slate-100 text-center">
        <p class="text-[10px] text-slate-400">Asante kwa biashara yako • Imetengenezwa kwa InvoicePro</p>
      </div>
    </div>
  </div>
</template>

<style>
@media print {
  body * { visibility: hidden; }
  .bg-white.rounded-xl, .bg-white.rounded-xl * { visibility: visible; }
  .bg-white.rounded-xl { position: absolute; left: 0; top: 0; width: 100%; }
}
</style>