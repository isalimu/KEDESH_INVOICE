<script setup>
import { computed, ref } from 'vue'
import { Download, Printer, CreditCard, PenTool, Smartphone } from 'lucide-vue-next'
import html2pdf from 'html2pdf.js'
import { invoiceService } from '../services/invoiceService'

const props = defineProps({
  invoice: { type: Object, default: () => ({}) },
  template: { type: String, default: 'ledger' },
  company: {
    type: Object,
    default: () => ({
      name: 'L WAGAKA BUSINESS CONSULTANT',
      address: 'Tabata Kinyerezi, Ilala\nDar Es Salaam',
      email: 'support@lwagakaconsultant.com',
      phone: '+255792196173',
      bank: {
        accountName: 'Lwagaka Business Consultant',
        accountNumber: '015C000UN7L00',
        bankName: 'CRDB',
      },
      stampUrl: '',
      signUrl: '',
      terms: 'This proforma invoice is valid for 7 days',
      footerNote: 'NB: This invoice shall be valid only when duly signed and stamped by the LBC.',
      thanks: 'Thank for your business with us!',
    }),
  },
})
const emit = defineEmits(['pay', 'sign', 'mobile-sign'])

const previewRef = ref(null)
const inv = computed(() => props.invoice || {})

const fmt = (n) =>
  new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 }).format(Math.round(Number(n) || 0))

const fmtDate = (d) => {
  if (!d) return '—'
  const dt = new Date(d)
  if (isNaN(dt)) return d
  return dt.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
}

const items = computed(() => {
  const raw = inv.value.items || []
  const filled = [...raw]
  while (filled.length < 4) filled.push({ description: '', qty: '', price: '', tax: 0 })
  return filled
})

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

const sheetClass = computed(() => {
  if (props.template === 'formal') return 'a4-sheet a4-sheet--formal'
  if (props.template === 'ledger') return 'a4-sheet a4-sheet--ledger'
  return 'a4-sheet'
})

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
  await html2pdf()
    .set({
      margin: 0,
      filename: `${inv.value.number || 'invoice'}.pdf`,
      image: { type: 'jpeg', quality: 0.98 },
      html2canvas: { scale: 2, useCORS: true },
      jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' },
    })
    .from(previewRef.value)
    .save()
}

function print() {
  window.print()
}
</script>

<template>
  <div>
    <!-- Toolbar (haichapishwi) -->
    <div class="no-print flex items-center justify-between mb-3 px-2">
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

    <!-- A4 Preview (inayochapishwa) -->
    <div class="a4-print-zone">
      <div class="a4-viewport">
        <div class="a4-scaler">
          <div ref="previewRef" :class="sheetClass">

            <!-- ============ HEADER ============ -->
            <div>
              <div class="flex justify-between items-start gap-4 pb-3 border-b-2 border-slate-900">
                <div class="text-[11px] leading-snug text-slate-700">
                  <h1 class="text-[15px] font-extrabold text-slate-900 uppercase tracking-wide mb-0.5">
                    {{ company.name }}
                  </h1>
                  <p class="whitespace-pre-line">{{ company.address }}</p>
                  <p>{{ company.email }}</p>
                  <p>{{ company.phone }}</p>
                </div>
                <div class="text-right">
                  <h2 class="text-[22px] font-extrabold text-slate-900 tracking-[0.2em]">INVOICE</h2>
                </div>
              </div>

              <!-- ============ META ============ -->
              <div class="grid grid-cols-2 gap-4 mt-3 text-[11px]">
                <div class="space-y-1">
                  <div class="flex gap-1">
                    <span class="font-bold text-slate-900 w-[95px]">Invoice Number</span>
                    <span class="font-bold text-slate-900">: {{ inv.number || '—' }}</span>
                  </div>
                  <div class="flex gap-1">
                    <span class="font-bold text-slate-900 w-[95px]">Due Date</span>
                    <span class="font-bold text-slate-900">: {{ fmtDate(inv.dueDate || inv.due_date) }}</span>
                  </div>
                  <div class="flex gap-1">
                    <span class="font-bold text-slate-900 w-[95px]">Invoice Date</span>
                    <span class="font-bold text-slate-900">: {{ fmtDate(inv.date) }}</span>
                  </div>
                </div>
                <div>
                  <p class="font-bold text-slate-900 mb-0.5">Invoice to:</p>
                  <p><span class="font-bold">Client Name:</span> {{ inv.to?.name || inv.customer_name || '—' }}</p>
                  <p><span class="font-bold">Address:</span> {{ inv.to?.address || '—' }}</p>
                  <p><span class="font-bold">Phone:</span> {{ inv.to?.phone || '—' }}</p>
                </div>
              </div>

              <!-- ============ ITEMS TABLE ============ -->
              <table class="w-full mt-4 border-collapse text-[11px]">
                <thead>
                  <tr class="bg-slate-900 text-white">
                    <th class="py-2 px-2 text-center font-bold w-[15%]">QUANTITY</th>
                    <th class="py-2 px-2 text-left font-bold w-[45%]">ITEM DESCRIPTION</th>
                    <th class="py-2 px-2 text-right font-bold w-[20%]">PRICE</th>
                    <th class="py-2 px-2 text-right font-bold w-[20%]">AMOUNT</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(it, i) in items" :key="i"
                    class="border-b border-slate-300 h-[22px]">
                    <td class="px-2 text-center text-slate-800">{{ it.qty || '' }}</td>
                    <td class="px-2 text-left text-slate-800">{{ it.description || '' }}</td>
                    <td class="px-2 text-right text-slate-800">{{ it.price ? fmt(it.price) : '' }}</td>
                    <td class="px-2 text-right text-slate-800 font-semibold">
                      {{ it.description ? fmt(Number(it.qty || 0) * Number(it.price || 0)) : '' }}
                    </td>
                  </tr>
                </tbody>
              </table>

              <!-- ============ PAYMENT + TOTALS ============ -->
              <div class="grid grid-cols-2 gap-6 mt-5 text-[11px]">
                <div>
                  <p class="font-bold text-slate-900 mb-1">Payment Method :</p>
                  <p><span class="font-bold">Account Name :</span> {{ company.bank.accountName }}</p>
                  <p><span class="font-bold">Account number:</span> {{ company.bank.accountNumber }}</p>
                  <p><span class="font-bold">Bank Name:</span> {{ company.bank.bankName }}</p>
                </div>
                <div class="text-right space-y-1">
                  <p class="font-extrabold text-slate-900 text-[12px]">
                    SUBTOTAL : {{ fmt(subtotal) }}
                  </p>
                  <p class="font-extrabold text-slate-900 text-[12px]">
                    TAX : {{ fmt(taxTotal) }}
                  </p>
                  <p class="font-extrabold text-slate-900 text-[13px]">
                    TOTAL : {{ fmt(total) }}
                  </p>
                </div>
              </div>

              <!-- ============ TERMS ============ -->
              <div class="mt-4 text-[11px]">
                <p class="font-bold text-slate-900 mb-0.5">Terms &amp; Conditions :</p>
                <p class="text-slate-700">{{ company.terms }}</p>
              </div>
            </div>

            <!-- ============ SIGNATURE / STAMP / FOOTER ============ -->
            <div class="mt-6">
              <div class="relative flex items-center justify-between h-[110px]">
                <div class="relative z-10 flex flex-col items-start w-[60%]">
                  <img v-if="inv.signature || company.signUrl"
                    :src="inv.signature || company.signUrl"
                    alt="Saini" class="h-[70px] object-contain mb-[-8px]" />
                  <div class="w-full border-t-2 border-dotted border-slate-900 pt-1">
                    <p class="font-bold text-slate-900 text-[13px]">CEO/COO Signature &amp; Stamp</p>
                  </div>
                </div>

                <div class="absolute right-2 -top-8 w-[130px] h-[130px] pointer-events-none">
                  <img v-if="company.stampUrl" :src="company.stampUrl" alt="Stamp"
                    class="w-full h-full object-contain opacity-90" />
                  <div v-else
                    class="w-full h-full rounded-full border-[3px] border-blue-700 flex flex-col items-center justify-center text-center rotate-[-12deg] opacity-80">
                    <div class="text-blue-700 font-extrabold text-2xl">LK</div>
                    <div class="text-blue-700 text-[9px] font-bold leading-tight px-2 mt-1">
                      LWAGAKA BUSINESS CONSULTANT
                    </div>
                    <div class="text-red-600 text-[11px] font-extrabold mt-1">
                      {{ fmtDate(inv.date) }}
                    </div>
                  </div>
                </div>
              </div>

              <div class="mt-3 space-y-1 text-[11px] text-slate-800">
                <p class="font-bold">{{ company.footerNote }}</p>
                <p class="font-bold">{{ company.thanks }}</p>
              </div>
            </div>

          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
@media print {
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; }
}
</style>