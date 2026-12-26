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
const selectedTemplate = ref('ledger')
const currentInvoice = ref(null)
const showPayment = ref(false)
const showSignature = ref(false)
const showMobileSign = ref(false)
const showTemplatePicker = ref(false)
const paying = ref(false)              // 🆕 kwa PaymentModal :submitting
const toast = ref(null)

const isAuthed = computed(() => !!localStorage.getItem('access_token'))

const companyInfo = {
  name: 'L WAGAKA BUSINESS CONSULTANT',
  address: 'Tabata Kinyerezi, Ilala\nDar Es Salaam',
  email: 'support@lwagakaconsultant.com',
  phone: '+255792196173',
  bank: {
    accountName: 'Lwagaka Business Consultant',
    accountNumber: '015C000UN7L00',
    bankName: 'CRDB',
  },
  stampUrl: '/stamp.png',
  signUrl: '/sign.png',
  terms: 'This proforma invoice is valid for 7 days',
  footerNote: 'NB: This invoice shall be valid only when duly signed and stamped by the LBC.',
  thanks: 'Thank for your business with us!',
}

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
function startFlow() {
  activeTab.value = 'gallery'
}

function onTemplateSelected(tplId) {
  selectedTemplate.value = tplId
  activeTab.value = 'form'
}

// Form → Payment (kama ni mpya), au hifadhi moja kwa moja (kama editing)
async function onFormSubmit(invoice) {
  if (invoice.id) {
    try {
      const saved = await save(invoice)
      editingInvoice.value = null
      notify(`Invoice ${saved.number || ''} imehifadhiwa!`)
      activeTab.value = 'history'
      return
    } catch (e) {
      notify('Imeshindwa kuhifadhi', 'error')
      return
    }
  }
  currentInvoice.value = invoice
  showPayment.value = true
}

// Payment success → hifadhi invoice + nenda success
async function onPaymentSuccess(payload) {
  paying.value = true
  try {
    const saved = await save({
      ...currentInvoice.value,
      status: 'paid',
      payment: payload,
    })
    currentInvoice.value = saved
    showPayment.value = false
    activeTab.value = 'success'
    notify('Malipo yamefanikiwa! Invoice yako tayari.')
  } catch (e) {
    currentInvoice.value = { ...currentInvoice.value, status: 'paid', payment: payload }
    showPayment.value = false
    activeTab.value = 'success'
    notify('Malipo yamefanikiwa!')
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
  selectedTemplate.value = inv.template || 'ledger'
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
      await invoiceService.saveSignature(currentInvoice.value.id, signature)
    }
    if (currentInvoice.value) currentInvoice.value.signature = signature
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
    invoice_number: inv.number || inv.invoice_number,
    client_name: inv.to?.name || inv.client_name,
  }
})

const demoInvoice = computed(() => ({
  id: null,
  number: 'LBC/INV/TRA-RT/2607-023',
  date: '2026-07-21',
  dueDate: '2026-07-28',
  status: 'draft',
  currency: 'TSh',
  to: { name: 'KEDESH LIMITED', address: 'DODOMA', phone: '+255 752 128 096', email: '' },
  items: [{ description: 'TRA monthly return (June, July)', qty: 2, price: 60000, tax: 0 }],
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

    <!-- FORM (Hatua 2) — BILA PREVIEW -->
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
            :loading="loading"
            @save="onFormSubmit"
            @cancel="activeTab = 'gallery'"
          />

          <div class="mt-6 p-4 rounded-xl bg-amber-50 border border-amber-200 flex items-start gap-3">
            <Lock class="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
            <div class="text-sm">
              <p class="font-bold text-amber-800">Invoice itazalishwa baada ya malipo</p>
              <p class="text-amber-700 text-xs mt-0.5">
                Ukibonyeza "Endelea kwenye Malipo", utapelekwa kwenye ukurasa wa malipo.
                Ukilipa, invoice yako itazalishwa na utaweza kuipakua PDF.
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
            Invoice yako imezalishwa. Unaweza kuipakua PDF sasa.
          </p>
        </div>

        <div class="card p-6 mb-6">
          <InvoicePreview
            :invoice="currentInvoice || demoInvoice"
            :template="selectedTemplate"
            :company="companyInfo"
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
      :default-amount="15000"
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