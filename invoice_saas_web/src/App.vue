<script setup>
import { ref, computed, onMounted } from 'vue'
import InvoiceForm from './components/InvoiceForm.vue'
import InvoicePreview from './components/InvoicePreview.vue'
import InvoiceList from './components/InvoiceList.vue'
import PaymentModal from './components/PaymentModal.vue'
import SignaturePad from './components/SignaturePad.vue'
import TemplatePicker from './components/TemplatePicker.vue'
import MobileSignModal from './components/MobileSignModal.vue'
import LandingPage from './components/LandingPage.vue'
import TemplateGallery from './components/TemplateGallery.vue'
import { useInvoices } from './composables/useInvoices'
import { invoiceService } from './services/invoiceService'
import {
  FileText, Plus, History, ArrowLeft, CheckCircle2, Lock, LogOut
} from 'lucide-vue-next'

const { invoices, loading, error, load, save, remove, totalCount, totalPaid, totalPending } = useInvoices()

// ============ VIEWS ============
// 'landing' | 'gallery' | 'form' | 'history' | 'success'
const activeTab = ref('landing')
const editingInvoice = ref(null)
const selectedTemplate = ref('emerald')
const currentInvoice = ref(null)
const showPayment = ref(false)
const showSignature = ref(false)
const showMobileSign = ref(false)
const showTemplatePicker = ref(false)
const paying = ref(false)
const toast = ref(null)
const paymentRequired = ref(null)   // 402 details kutoka backend

const isAuthed = computed(() => !!localStorage.getItem('access_token'))

onMounted(() => {
  if (isAuthed.value) {
    activeTab.value = 'gallery'
    load()
  }
})

function notify(msg, type = 'success') {
  toast.value = { msg, type }
  setTimeout(() => (toast.value = null), 3000)
}

// ============ FLOW ============
function startFlow() { activeTab.value = 'gallery' }

function onTemplateSelected(tplId) {
  selectedTemplate.value = tplId
  activeTab.value = 'form'
}

// Form → hifadhi kwanza, kisha jaribu PDF
async function onFormSubmit(invoice) {
  if (invoice.id) {
    try {
      const saved = await save(invoice)
      editingInvoice.value = null
      notify(`Invoice ${saved.invoice_number || ''} imehifadhiwa!`)
      activeTab.value = 'history'
      return
    } catch (e) {
      notify('Imeshindwa kuhifadhi: ' + (error.value?.toString() || 'jaribu tena'), 'error')
      return
    }
  }

  // Mpya → hifadhi kwanza
  try {
    const saved = await save(invoice)
    currentInvoice.value = saved
    // Jaribu kupakua PDF → kama 402, onyesha payment
    await tryDownloadPdf(saved)
  } catch (e) {
    notify('Imeshindwa kuhifadhi invoice', 'error')
  }
}

// Jaribu kupakua PDF (402 → payment modal)
async function tryDownloadPdf(inv) {
  try {
    const res = await invoiceService.downloadPdf(inv.id)

    if (res.blob) {
      // Tayari ameshalipa — pakua moja kwa moja
      triggerDownload(res.blob, inv.invoice_number)
      activeTab.value = 'success'
      notify('PDF imepakuliwa!')
    } else if (res.paymentRequired) {
      // 402 → onyesha malipo
      paymentRequired.value = res.details
      showPayment.value = true
    }
  } catch (e) {
    // 402 inaweza kuwa error response — angalia
    if (e.response?.status === 402) {
      paymentRequired.value = e.response.data
      showPayment.value = true
    } else {
      notify('Imeshindwa kupakua PDF', 'error')
    }
  }
}

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${filename || 'invoice'}.pdf`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

// Payment success → jaribu PDF tena
async function onPaymentSuccess(payload) {
  paying.value = true
  try {
    if (currentInvoice.value?.id) {
      await tryDownloadPdf(currentInvoice.value)
    }
    showPayment.value = false
    activeTab.value = 'success'
    notify('Malipo yamefanikiwa!')
  } catch (e) {
    notify('Imeshindwa kupakua PDF', 'error')
  } finally {
    paying.value = false
  }
}

function onPaymentCancel() {
  if (paying.value) return
  showPayment.value = false
  activeTab.value = 'form'
}

// ============ HISTORY / EDIT ============
function goToHistory() {
  activeTab.value = 'history'
  load()
}
function editInvoice(inv) {
  editingInvoice.value = inv
  selectedTemplate.value = inv.template_style || 'emerald'
  activeTab.value = 'form'
}
function newInvoice() {
  editingInvoice.value = null
  activeTab.value = 'form'
}
async function handleDelete(id) {
  if (!confirm('Una uhakika unataka kufuta invoice hii?')) return
  try {
    await remove(id)
    notify('Invoice imefutwa')
  } catch {
    notify('Imeshindwa kufuta', 'error')
  }
}

// ============ PAYMENT (kutoka history) ============
function openPayment(inv) {
  currentInvoice.value = inv
  showPayment.value = true
}

// ============ SIGNATURE ============
function openSignature(inv) {
  currentInvoice.value = inv
  showSignature.value = true
}
function openMobileSign(inv) {
  currentInvoice.value = inv
  showMobileSign.value = true
}
async function onSignatureSaved(signature) {
  try {
    if (currentInvoice.value?.id) {
      await invoiceService.uploadSignature(currentInvoice.value.id, signature.file, signature.signerName)
    }
    showSignature.value = false
    showMobileSign.value = false
    notify('Saini imehifadhiwa')
  } catch {
    notify('Imeshindwa kuhifadhi saini', 'error')
  }
}

function logout() {
  localStorage.clear()
  activeTab.value = 'landing'
  invoices.value = []
}

// ============ PAYMENT INVOICE (field aliases) ============
const paymentInvoice = computed(() => {
  const inv = currentInvoice.value
  if (!inv) return null
  return {
    ...inv,
    invoice_number: inv.invoice_number || inv.number,
    client_name: inv.client_detail?.name || inv.client_name || inv.to?.name,
    amount: paymentRequired.value?.single_doc_amount || 1000,
  }
})

const demoInvoice = computed(() => ({
  id: null,
  invoice_number: 'INV-2026-0001',
  issue_date: '2026-07-21',
  due_date: '2026-07-28',
  status: 'UNPAID',
  currency: 'TZS',
  tax_rate: 0,
  client_detail: { name: 'KEDESH LIMITED', address: 'DODOMA', phone: '+255 752 128 096' },
  items: [{ description: 'TRA monthly return (June, July)', quantity: 2, unit_price: 60000 }],
  notes: '',
}))
</script>

<template>
  <div class="min-h-screen">
    <!-- TOAST -->
    <transition name="toast">
      <div v-if="toast"
        :class="['fixed top-6 right-6 z-50 px-5 py-3 rounded-xl shadow-lg text-sm font-semibold text-white',
          toast.type === 'error' ? 'bg-red-500' : 'bg-emerald-500']">
        {{ toast.msg }}
      </div>
    </transition>

    <!-- LANDING -->
    <LandingPage v-if="activeTab === 'landing'" @start="startFlow" />

    <!-- GALLERY (Hatua 1) -->
    <TemplateGallery
      v-else-if="activeTab === 'gallery'"
      @select="onTemplateSelected"
      @back="activeTab = 'landing'"
    />

    <!-- FORM (Hatua 2) -->
    <div v-else-if="activeTab === 'form'" class="min-h-screen bg-gradient-to-b from-white via-brand-50/30 to-slate-50">
      <header class="bg-white/80 backdrop-blur-lg border-b border-slate-200 sticky top-0 z-40">
        <div class="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <button @click="activeTab = 'gallery'"
            class="flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-slate-800">
            <ArrowLeft class="w-4 h-4" /> Rudi
          </button>
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-600 to-brand-500 flex items-center justify-center">
              <FileText class="w-5 h-5 text-white" />
            </div>
            <span class="font-bold text-slate-800">InvoicePro</span>
          </div>
          <button @click="goToHistory"
            class="text-sm font-semibold text-slate-600 hover:text-slate-800 flex items-center gap-1.5">
            <History class="w-4 h-4" /> Historia
          </button>
        </div>
      </header>

      <main class="max-w-4xl mx-auto px-6 py-10">
        <div class="mb-8">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-bold text-brand-600">HATUA 2 KATI YA 3</span>
            <span class="text-xs text-slate-500">Jaza taarifa zako</span>
          </div>
          <div class="h-2 bg-slate-200 rounded-full overflow-hidden">
            <div class="h-full bg-gradient-to-r from-brand-600 to-brand-500 rounded-full" style="width: 66%"></div>
          </div>
        </div>

        <div class="card p-8">
          <div class="flex items-center justify-between mb-6">
            <div>
              <h2 class="text-2xl font-extrabold text-slate-800 mb-1">
                {{ editingInvoice ? 'Hariri Invoice' : 'Taarifa za Invoice' }}
              </h2>
              <p class="text-sm text-slate-500">
                Template: <span class="font-semibold text-brand-600 capitalize">{{ selectedTemplate }}</span>
              </p>
            </div>
            <button @click="showTemplatePicker = true"
              class="text-xs px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 font-semibold text-slate-600">
              Badilisha Template
            </button>
          </div>

          <InvoiceForm
            :invoice="editingInvoice"
            :template="selectedTemplate"
            :loading="loading"
            @save="onFormSubmit"
            @cancel="activeTab = 'gallery'"
          />

          <div class="mt-6 p-4 rounded-xl bg-amber-50 border border-amber-200 flex items-start gap-3">
            <Lock class="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
            <div class="text-sm">
              <p class="font-bold text-amber-800">PDF inahitaji malipo</p>
              <p class="text-amber-700 text-xs mt-0.5">
                Invoice itahifadhiwa kwanza. Ili kupakua PDF, utahitaji kulipa
                <strong>TZS 1,000</strong> kwa invoice hii au <strong>TZS 10,000</strong> kwa mwezi mzima.
              </p>
            </div>
          </div>
        </div>
      </main>
    </div>

    <!-- HISTORY -->
    <div v-else-if="activeTab === 'history'" class="min-h-screen bg-gradient-to-b from-white via-brand-50/30 to-slate-50">
      <header class="bg-white/80 backdrop-blur-lg border-b border-slate-200 sticky top-0 z-40">
        <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <button @click="activeTab = 'gallery'"
            class="flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-slate-800">
            <ArrowLeft class="w-4 h-4" /> Rudi
          </button>
          <h1 class="text-lg font-bold text-slate-800">Historia ya Invoice</h1>
          <button @click="newInvoice" class="btn-primary text-sm py-2 px-4">
            <Plus class="w-4 h-4" /> Mpya
          </button>
        </div>
      </header>
      <main class="max-w-6xl mx-auto px-6 py-8">
        <InvoiceList
          :invoices="invoices"
          :loading="loading"
          :total-paid="totalPaid"
          :total-pending="totalPending"
          @edit="editInvoice"
          @delete="handleDelete"
          @create="newInvoice"
          @pay="openPayment"
          @sign="openSignature"
        />
      </main>
    </div>

    <!-- SUCCESS (Hatua 3) -->
    <div v-else-if="activeTab === 'success'" class="min-h-screen bg-gradient-to-b from-emerald-50 via-white to-brand-50/30">
      <div class="max-w-4xl mx-auto px-6 py-12">
        <div class="text-center mb-10">
          <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-emerald-100 mb-5">
            <CheckCircle2 class="w-12 h-12 text-emerald-600" />
          </div>
          <h1 class="text-3xl md:text-4xl font-extrabold text-slate-900 mb-3">
            Malipo Yamefanikiwa! 🎉
          </h1>
          <p class="text-slate-600 text-lg">
            Invoice yako imezalishwa. PDF imepakuliwa.
          </p>
        </div>

        <div class="card p-6 mb-6">
          <InvoicePreview
            :invoice="currentInvoice || demoInvoice"
            :template="selectedTemplate"
            @pay="() => {}"
            @sign="openSignature"
            @mobile-sign="openMobileSign"
          />
        </div>

        <div class="flex flex-wrap gap-3 justify-center">
          <button @click="goToHistory" class="btn-secondary">
            <History class="w-4 h-4" /> Tazama Historia
          </button>
          <button @click="activeTab = 'gallery'" class="btn-primary">
            <Plus class="w-4 h-4" /> Tengeneza Nyingine
          </button>
        </div>
      </div>
    </div>

    <!-- MODALS -->
    <PaymentModal
      :open="showPayment"
      :invoice="paymentInvoice"
      :default-amount="paymentRequired?.single_doc_amount || 1000"
      currency="TZS"
      :submitting="paying"
      @close="onPaymentCancel"
      @pay="onPaymentSuccess"
    />
    <SignaturePad v-if="showSignature"
      @close="showSignature = false" @saved="onSignatureSaved" />
    <MobileSignModal v-if="showMobileSign" :invoice="currentInvoice"
      @close="showMobileSign = false" @saved="onSignatureSaved" />
    <TemplatePicker v-if="showTemplatePicker" :selected="selectedTemplate"
      @select="(t) => { selectedTemplate = t; showTemplatePicker = false }"
      @close="showTemplatePicker = false" />
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateX(20px); }
</style>