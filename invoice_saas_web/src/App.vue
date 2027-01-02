<script setup>
import { ref, computed, onMounted } from 'vue'
import api from './api'
import InvoiceForm from './components/InvoiceForm.vue'
import InvoicePreview from './components/InvoicePreview.vue'
import InvoiceList from './components/InvoiceList.vue'
import PaymentModal from './components/PaymentModal.vue'
import SignaturePad from './components/SignaturePad.vue'
import MobileSignModal from './components/MobileSignModal.vue'
import GoogleSignInButton from './components/GoogleSignInButton.vue'
import { useInvoices } from './composables/useInvoices'
import { invoiceService } from './services/invoiceService'
import {
  FileText, Plus, History, CheckCircle2, LogOut
} from 'lucide-vue-next'

// Weka `false` ukimaliza kuzalisha invoice na kutaka kurudisha gate ya AzamPay
const BYPASS_PAYMENT_FOR_TESTING = true

const { invoices, loading, error, load, save, remove, totalPaid, totalPending } = useInvoices()

// ============ VIEWS ============
// 'form' | 'history' | 'success'
const activeTab = ref('form')
const editingInvoice = ref(null)
const templateStyle = 'corporate'
const currentInvoice = ref(null)
const showPayment = ref(false)
const showSignature = ref(false)
const showMobileSign = ref(false)
const paying = ref(false)
const toast = ref(null)
const paymentRequired = ref(null)

const accessToken = ref(localStorage.getItem('access_token') || '')
const isAuthed = computed(() => !!accessToken.value)

onMounted(() => {
  if (isAuthed.value) {
    activeTab.value = 'form'
    load()
  }
})

function notify(msg, type = 'success') {
  toast.value = { msg, type }
  setTimeout(() => (toast.value = null), 3000)
}

async function onGoogleLoginSuccess(data) {
  accessToken.value = data?.access || localStorage.getItem('access_token') || ''
  activeTab.value = 'form'
  await load()
  notify(`Karibu ${data?.name || data?.email || 'kwenye mfumo'}!`)
}

// Form -> hifadhi kwanza, kisha jaribu PDF
async function onFormSubmit(invoice) {
  const payload = { ...invoice, template_style: templateStyle }

  if (payload.id) {
    try {
      const saved = await save(payload)
      editingInvoice.value = null
      notify(`Invoice ${saved.invoice_number || ''} imehifadhiwa!`)
      activeTab.value = 'history'
      return
    } catch {
      notify('Imeshindwa kuhifadhi: ' + (error.value?.toString() || 'jaribu tena'), 'error')
      return
    }
  }

  try {
    const saved = await save(payload)
    currentInvoice.value = saved
    await tryDownloadPdf(saved)
  } catch {
    notify('Imeshindwa kuhifadhi invoice', 'error')
  }
}

async function tryDownloadPdf(inv) {
  try {
    const res = await invoiceService.downloadPdf(inv.id)

    if (res?.blob) {
      triggerDownload(res.blob, inv.invoice_number)
      paymentRequired.value = null
      showPayment.value = false
      activeTab.value = 'success'
      notify('PDF imepakuliwa!')
      return
    }

    if (BYPASS_PAYMENT_FOR_TESTING) {
      paymentRequired.value = null
      showPayment.value = false
      activeTab.value = 'success'
      notify('Invoice imehifadhiwa (bypass ya malipo imewashwa).')
      return
    }

    if (res?.paymentRequired) {
      paymentRequired.value = res.details || null
      showPayment.value = true
    }
  } catch (e) {
    if (BYPASS_PAYMENT_FOR_TESTING && e.response?.status === 402) {
      paymentRequired.value = null
      showPayment.value = false
      activeTab.value = 'success'
      notify('Invoice imehifadhiwa (bypass ya malipo imewashwa).')
      return
    }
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
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 60_000)
}

async function onPaymentSuccess(payload) {
  paying.value = true
  try {
    await api.post('/api/billing/checkout/', {
      provider: payload.provider,
      phone: payload.phone,
      plan: payload.plan,
      invoice_id: payload.invoiceId || currentInvoice.value?.id,
    })
    showPayment.value = false
    notify('Ombi la AzamPay limetumwa kwenye simu yako. Thibitisha kisha jaribu kupakua.')
    if (currentInvoice.value?.id) {
      await tryDownloadPdf(currentInvoice.value)
    }
  } catch (e) {
    const detail = e.response?.data?.detail || 'Malipo hayajakamilika.'
    notify(detail, 'error')
  } finally {
    paying.value = false
  }
}

function onPaymentCancel() {
  if (paying.value) return
  showPayment.value = false
  activeTab.value = currentInvoice.value?.id ? 'history' : 'form'
}

function goToHistory() {
  activeTab.value = 'history'
  load()
}
function editInvoice(inv) {
  editingInvoice.value = inv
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

function openPayment(inv) {
  if (BYPASS_PAYMENT_FOR_TESTING) {
    tryDownloadPdf(inv)
    return
  }
  currentInvoice.value = inv
  paymentRequired.value = null
  showPayment.value = true
}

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
      const updated = await invoiceService.uploadSignature(
        currentInvoice.value.id,
        signature.file,
        signature.signerName
      )
      currentInvoice.value = updated
      await load()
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
  accessToken.value = ''
  currentInvoice.value = null
  editingInvoice.value = null
  invoices.value = []
}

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
      <div
        v-if="toast"
        :class="[
          'fixed top-6 right-6 z-50 px-5 py-3 rounded-xl shadow-lg text-sm font-semibold text-white',
          toast.type === 'error' ? 'bg-red-500' : 'bg-emerald-500'
        ]"
      >
        {{ toast.msg }}
      </div>
    </transition>

    <!-- GOOGLE SIGN-IN ONLY -->
    <div
      v-if="!isAuthed"
      class="min-h-screen bg-slate-100 flex items-center justify-center p-6"
    >
      <div class="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <div class="mx-auto mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-slate-900">
          <FileText class="h-5 w-5 text-white" />
        </div>
        <h1 class="text-xl font-bold text-slate-900">Kedesh PayDocs</h1>
        <p class="mt-1 text-xs text-slate-500">Ingia na Google ili kutengeneza invoice</p>
        <div class="mt-6">
          <GoogleSignInButton
            @success="onGoogleLoginSuccess"
            @error="(msg) => notify(msg, 'error')"
          />
        </div>
      </div>
    </div>

    <!-- FORM (Moja kwa moja baada ya Google Sign-In) -->
    <div v-else-if="activeTab === 'form'" class="min-h-screen bg-slate-50">
      <header class="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div class="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-xl bg-slate-900 flex items-center justify-center">
              <FileText class="w-5 h-5 text-white" />
            </div>
            <span class="font-bold text-slate-900">Kedesh PayDocs</span>
          </div>
          <div class="flex items-center gap-3">
            <button
              @click="goToHistory"
              class="text-sm font-semibold text-slate-600 hover:text-slate-900 flex items-center gap-1.5"
            >
              <History class="w-4 h-4" /> Historia
            </button>
            <button
              @click="logout"
              class="text-sm font-semibold text-slate-500 hover:text-red-600 flex items-center gap-1"
              title="Toka"
            >
              <LogOut class="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      <main class="max-w-4xl mx-auto px-6 py-10">
        <div class="card p-8">
          <div class="mb-6">
            <h2 class="text-2xl font-extrabold text-slate-900 mb-1">
              {{ editingInvoice ? 'Hariri Invoice' : 'Jaza Taarifa za Invoice' }}
            </h2>
            <p class="text-sm text-slate-500">
              Muundo rasmi wa ofisi (A4 Corporate) — hifadhi kisha zalisha PDF.
            </p>
          </div>

          <InvoiceForm
            :invoice="editingInvoice"
            :template="templateStyle"
            :loading="loading"
            @save="onFormSubmit"
            @cancel="newInvoice"
          />
        </div>
      </main>
    </div>

    <!-- HISTORY -->
    <div v-else-if="activeTab === 'history'" class="min-h-screen bg-slate-50">
      <header class="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <h1 class="text-lg font-bold text-slate-900">Historia ya Invoice</h1>
          <div class="flex items-center gap-2">
            <button @click="newInvoice" class="btn-primary text-sm py-2 px-4">
              <Plus class="w-4 h-4" /> Mpya
            </button>
            <button @click="logout" class="p-2 text-slate-500 hover:text-red-600" title="Toka">
              <LogOut class="w-4 h-4" />
            </button>
          </div>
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

    <!-- SUCCESS -->
    <div v-else-if="activeTab === 'success'" class="min-h-screen bg-slate-50">
      <div class="max-w-4xl mx-auto px-6 py-12">
        <div class="text-center mb-10">
          <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-emerald-100 mb-5">
            <CheckCircle2 class="w-12 h-12 text-emerald-600" />
          </div>
          <h1 class="text-3xl md:text-4xl font-extrabold text-slate-900 mb-3">
            Invoice Imezalishwa!
          </h1>
          <p class="text-slate-600 text-lg">
            PDF yako imepakuliwa.
          </p>
        </div>

        <div class="card p-6 mb-6">
          <InvoicePreview
            :invoice="currentInvoice || demoInvoice"
            :template="templateStyle"
            @pay="() => {}"
            @sign="openSignature"
            @mobile-sign="openMobileSign"
          />
        </div>

        <div class="flex flex-wrap gap-3 justify-center">
          <button @click="goToHistory" class="btn-secondary">
            <History class="w-4 h-4" /> Tazama Historia
          </button>
          <button @click="newInvoice" class="btn-primary">
            <Plus class="w-4 h-4" /> Tengeneza Nyingine
          </button>
        </div>
      </div>
    </div>

    <!-- MODALS -->
    <PaymentModal
      v-if="!BYPASS_PAYMENT_FOR_TESTING"
      :open="showPayment"
      :invoice="paymentInvoice"
      :default-amount="paymentRequired?.single_doc_amount || 1000"
      currency="TZS"
      :submitting="paying"
      @close="onPaymentCancel"
      @pay="onPaymentSuccess"
    />
    <SignaturePad
      v-if="showSignature"
      @close="showSignature = false"
      @saved="onSignatureSaved"
    />
    <MobileSignModal
      :open="showMobileSign"
      :invoice-number="currentInvoice?.invoice_number || ''"
      :client-name="currentInvoice?.client_detail?.name || currentInvoice?.client_name || ''"
      :initial-signer-name="currentInvoice?.signer_name || ''"
      @close="showMobileSign = false"
      @save="onSignatureSaved"
    />
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateX(20px); }
</style>