<script setup>
import { computed, ref } from 'vue'
import { Download, Printer, CreditCard, PenTool, Smartphone } from 'lucide-vue-next'
import html2pdf from 'html2pdf.js'
import { invoiceService } from '../services/invoiceService'

const props = defineProps({
  invoice: { type: Object, default: () => ({}) },
  template: { type: String, default: 'emerald' },
})
const emit = defineEmits(['pay', 'sign', 'mobile-sign'])

const previewRef = ref(null)
const inv = computed(() => props.invoice || {})
const comp = computed(() => inv.value.company_detail || inv.value.company || {})
const client = computed(() => inv.value.client_detail || inv.value.client || {})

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
  while (filled.length < 4) filled.push({ description: '', quantity: '', unit_price: '' })
  return filled
})

const subtotal = computed(() =>
  (inv.value.items || []).reduce(
    (s, it) => s + Number(it.quantity || 0) * Number(it.unit_price || 0),
    0
  )
)
const taxAmount = computed(() => (subtotal.value * (Number(inv.value.tax_rate) || 0)) / 100)
const total = computed(() => subtotal.value + taxAmount.value)

const sheetClass = computed(() => {
  if (props.template === 'corporate') return 'a4-sheet a4-sheet--formal'
  if (props.template === 'emerald') return 'a4-sheet a4-sheet--ledger'
  return 'a4-sheet'
})

async function downloadPDF() {
  if (inv.value.id) {
    try {
      const res = await invoiceService.downloadPdf(inv.value.id)
      if (res.paymentRequired) {
        emit('pay', inv.value)
        return
      }
      if (res.blob) {
        const url = URL.createObjectURL(res.blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `${inv.value.invoice_number || 'invoice'}.pdf`
        a.click()
        URL.revokeObjectURL(url)
        return
      }
    } catch (e) {
      console.warn('Backend PDF imeshindwa:', e)
    }
  }
  if (!previewRef.value) return
  await html2pdf()
    .set({
      margin: 0,
      filename: `${inv.value.invoice_number || 'invoice'}.pdf`,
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
    <!-- Toolbar -->
    <div class="no-print flex items-center justify-between mb-3 px-2">
      <h3 class="text-sm font-bold text-slate-700">Onyesho la Invoice</h3>
      <div class="flex gap-2">
        <button
          @click="emit('pay', inv)"
          title="Lipa"
          class="p-2 rounded-lg bg-emerald-50 hover:bg-emerald-100 transition text-emerald-600"
        >
          <CreditCard class="w-4 h-4" />
        </button>
        <button
          @click="emit('sign', inv)"
          title="Saini"
          class="p-2 rounded-lg bg-purple-50 hover:bg-purple-100 transition text-purple-600"
        >
          <PenTool class="w-4 h-4" />
        </button>
        <button
          @click="emit('mobile-sign', inv)"
          title="Saini kwa simu"
          class="p-2 rounded-lg bg-blue-50 hover:bg-blue-100 transition text-blue-600"
        >
          <Smartphone class="w-4 h-4" />
        </button>
        <button
          @click="print"
          title="Chapisha"
          class="p-2 rounded-lg bg-slate-100 hover:bg-slate-200 transition text-slate-600"
        >
          <Printer class="w-4 h-4" />
        </button>
        <button
          @click="downloadPDF"
          title="Pakua PDF"
          class="p-2 rounded-lg bg-brand-600 hover:bg-brand-700 transition text-white"
        >
          <Download class="w-4 h-4" />
        </button>
      </div>
    </div>

    <!-- A4 Preview -->
    <div class="a4-print-zone">
      <div class="a4-viewport">
        <div class="a4-scaler">
          <div ref="previewRef" :class="sheetClass" class="invoice-lbc">

            <!-- ============ TOP HEADER ============ -->
            <div class="relative">
              <div class="flex justify-between items-start">
                <!-- Left: Logo + Company -->
                <div class="flex items-start gap-4">
                  <!-- Logo LK -->
                  <div class="flex-shrink-0">
                    <div class="w-[70px] h-[70px] relative">
                      <!-- Fallback LK logo -->
                      <div v-if="!comp.logo" class="w-full h-full flex flex-col items-center justify-center">
                        <div class="text-[26px] font-black leading-none">
                          <span class="text-blue-700">L</span>
                          <span class="text-slate-900">K</span>
                        </div>
                        <div class="text-[6px] font-bold text-slate-700 tracking-tight mt-0.5 text-center leading-tight">
                          LWAGAKA<br />BUSINESS CONSULTANT
                        </div>
                      </div>
                      <img v-else :src="comp.logo" alt="Logo" class="w-full h-full object-contain" />
                    </div>
                  </div>

                  <!-- Company text -->
                  <div class="text-[10px] leading-snug text-slate-800 pt-1">
                    <p class="whitespace-pre-line italic">{{ comp.address || 'Tabata Kinyerezi, Ilala\nDar Es Salaam' }}</p>
                    <p class="italic">{{ comp.email || 'support@lwagakaconsultant.com' }}</p>
                    <p class="italic">{{ comp.phone || '+255792196173' }}</p>
                  </div>
                </div>
              </div>

              <!-- INVOICE + Meta (right side) -->
              <div class="absolute right-0 top-[40px] text-right">
                <h1 class="text-[32px] font-extrabold tracking-[0.15em] text-[#1e3a8a]">
                  INVOICE
                </h1>
                <div class="mt-1 text-[10px] text-slate-800 space-y-0.5">
                  <div class="flex justify-end gap-2">
                    <span class="text-slate-600">Invoice Number</span>
                    <span class="font-semibold">: {{ inv.invoice_number || '—' }}</span>
                  </div>
                  <div class="flex justify-end gap-2">
                    <span class="text-slate-600">Due Date</span>
                    <span class="font-semibold">: {{ fmtDate(inv.due_date) }}</span>
                  </div>
                  <div class="flex justify-end gap-2">
                    <span class="text-slate-600">Invoice Date</span>
                    <span class="font-semibold">: {{ fmtDate(inv.issue_date) }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- ============ INVOICE TO ============ -->
            <div class="mt-[100px] text-[10px]">
              <p class="font-semibold text-slate-800 mb-1">Invoice to:</p>
              <div class="pl-4 space-y-0.5">
                <p>
                  <span class="font-bold text-[#1e3a8a]">Client Name:</span>
                  <span class="ml-1 font-bold text-slate-900">{{ client.name || '—' }}</span>
                </p>
                <p>
                  <span class="font-semibold text-slate-700">Address:</span>
                  <span class="ml-1">{{ client.address || '—' }}</span>
                </p>
                <p>
                  <span class="font-semibold text-slate-700">Phone:</span>
                  <span class="ml-1">{{ client.phone || '—' }}</span>
                </p>
              </div>
            </div>

            <!-- ============ ITEMS TABLE ============ -->
            <table class="w-full mt-5 border-collapse text-[10px]">
              <thead>
                <tr>
                  <th class="py-2 px-2 text-center font-bold text-slate-900 w-[15%]" style="background:#93c5fd">
                    QUANTITY
                  </th>
                  <th class="py-2 px-2 text-center font-bold text-slate-900 w-[45%]" style="background:#93c5fd">
                    ITEM DESCRIPTION
                  </th>
                  <th class="py-2 px-2 text-center font-bold text-slate-900 w-[20%]" style="background:#93c5fd">
                    PRICE
                  </th>
                  <th class="py-2 px-2 text-center font-bold text-slate-900 w-[20%]" style="background:#93c5fd">
                    AMOUNT
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(it, i) in items"
                  :key="i"
                  class="border-b border-slate-200 h-[24px]"
                  :class="i % 2 === 1 ? 'bg-slate-50' : ''"
                >
                  <td class="px-2 text-center text-slate-800">{{ it.quantity || '' }}</td>
                  <td class="px-2 text-left text-slate-800">{{ it.description || '' }}</td>
                  <td class="px-2 text-right text-slate-800">
                    {{ it.unit_price ? fmt(it.unit_price) : '' }}
                  </td>
                  <td class="px-2 text-right text-slate-800 font-semibold">
                    {{ it.description ? fmt(Number(it.quantity || 0) * Number(it.unit_price || 0)) : '' }}
                  </td>
                </tr>
              </tbody>
            </table>

            <!-- ============ PAYMENT + TOTALS ============ -->
            <div class="grid grid-cols-2 gap-6 mt-6 text-[10px]">
              <!-- Payment Method -->
              <div class="pt-2">
                <p class="font-bold text-slate-900 mb-1">Payment Method :</p>
                <div class="space-y-0.5 text-slate-800">
                  <p><span class="font-semibold">Account Name :</span> {{ comp.payment_details ? '' : 'Lwagaka Business Consultant' }}</p>
                  <p v-if="comp.payment_details" class="whitespace-pre-line">{{ comp.payment_details }}</p>
                  <template v-else>
                    <p><span class="font-semibold">Account number:</span> 015C000UN7L00</p>
                    <p><span class="font-semibold">Bank Name:</span> CRDB</p>
                  </template>
                </div>
              </div>

              <!-- Totals -->
              <div class="text-right space-y-0.5">
                <div class="flex justify-end gap-2">
                  <span class="font-bold text-slate-900 w-[70px] text-left">SUBTOTAL :</span>
                  <span class="font-semibold w-[70px] text-right">{{ fmt(subtotal) }}</span>
                </div>
                <div class="flex justify-end gap-2">
                  <span class="font-bold text-slate-900 w-[70px] text-left">TAX :</span>
                  <span class="font-semibold w-[70px] text-right">{{ fmt(taxAmount) }}</span>
                </div>
                <div class="flex justify-end gap-2">
                  <span class="font-bold text-slate-900 w-[70px] text-left">TOTAL :</span>
                  <span class="font-bold w-[70px] text-right">{{ fmt(total) }}</span>
                </div>
              </div>
            </div>

            <!-- ============ TERMS ============ -->
            <div class="mt-5 text-[10px]">
              <p class="font-bold text-slate-900 mb-1">Terms &amp; Conditions :</p>
              <p class="text-slate-800 italic whitespace-pre-line">
                {{ inv.notes || 'This proforma invoice is valid for 7 days' }}
              </p>
            </div>

            <!-- ============ SIGNATURE / STAMP / FOOTER ============ -->
            <div class="mt-8 relative">
              <!-- Stamp (absolute, overlapping) -->
              <div class="absolute right-[80px] -top-[30px] w-[130px] h-[130px] pointer-events-none">
                <img v-if="comp.stamp" :src="comp.stamp" alt="Stamp" class="w-full h-full object-contain opacity-90" />
                <div
                  v-else
                  class="w-full h-full rounded-full border-[2.5px] border-blue-700 flex flex-col items-center justify-center text-center rotate-[-8deg] opacity-85"
                >
                  <div class="text-blue-700 font-extrabold text-[22px] leading-none">LK</div>
                  <div class="text-blue-700 text-[6px] font-bold leading-tight px-3 mt-1">
                    LWAGAKA BUSINESS CONSULTANT
                  </div>
                  <div class="text-red-600 text-[9px] font-extrabold mt-1">
                    {{ fmtDate(inv.issue_date) }}
                  </div>
                  <div class="text-blue-700 text-[5px] font-semibold mt-0.5">
                    +255 792 196 173
                  </div>
                </div>
              </div>

              <!-- Signature + dotted line -->
              <div class="w-[55%] relative">
                <div class="h-[50px] flex items-end mb-[-6px]">
                  <img
                    v-if="inv.signature || comp.signature"
                    :src="inv.signature || comp.signature"
                    alt="Saini"
                    class="h-full object-contain"
                  />
                  <svg v-else viewBox="0 0 180 55" class="h-full w-auto opacity-80">
                    <path
                      d="M10,45 Q30,5 55,35 T95,25 T140,40 T170,30"
                      stroke="#1e3a8a"
                      stroke-width="2.5"
                      fill="none"
                      stroke-linecap="round"
                    />
                    <path
                      d="M50,15 Q70,35 85,10"
                      stroke="#1e3a8a"
                      stroke-width="1.5"
                      fill="none"
                      stroke-linecap="round"
                    />
                  </svg>
                </div>
                <div class="border-t-2 border-dotted border-slate-900 pt-1">
                  <p class="font-bold text-slate-900 text-[11px] text-center">
                    CEO/COO Signature &amp; Stamp
                  </p>
                </div>
              </div>

              <!-- Footer note (red) -->
              <div class="mt-6">
                <p class="text-[9px] font-bold text-red-600">
                  NB: This invoice shall be valid only when duly signed and stamped by the LBC.
                </p>
              </div>

              <!-- Thank you (blue, large) -->
              <div class="mt-1">
                <p class="text-[16px] font-bold text-[#1e3a8a] leading-tight">
                  Thank for your<br />business with us !
                </p>
              </div>
            </div>

            <!-- ============ BOTTOM-RIGHT TRIANGLE ============ -->
            <div class="absolute bottom-0 right-0 w-[120px] h-[90px] overflow-hidden">
              <div
                class="absolute -bottom-[30px] -right-[30px] w-[150px] h-[150px] rotate-45"
                style="background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.invoice-lbc {
  position: relative;
  overflow: hidden;
  font-family: 'Georgia', 'Times New Roman', serif;
}

.invoice-lbc table {
  border-spacing: 0;
}

@media print {
  thead {
    display: table-header-group;
  }
  tr {
    page-break-inside: avoid;
  }
}
</style>