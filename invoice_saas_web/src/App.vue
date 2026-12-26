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
import { useInvoices } from './composables/useInvoices'
import { invoiceService } from './services/invoiceService'
import { FileText, Plus, History, Sparkles, LogOut } from 'lucide-vue-next'

const { invoices, loading, error, load, save, remove, totalCount, totalPaid, totalPending } = useInvoices()

const activeTab = ref('landing')
const editingInvoice = ref(null)
const showPayment = ref(false)
const showSignature = ref(false)
const showMobileSign = ref(false)
const showTemplatePicker = ref(false)
const selectedTemplate = ref('classic')
const currentInvoice = ref(null)
const toast = ref(null)

const isAuthed = computed(() => !!localStorage.getItem('access_token'))

onMounted(() => {
  if (isAuthed.value) {
    activeTab.value = 'create'
    load()
  }
})

function notify(msg, type = 'success') {
  toast.value = { msg, type }
  setTimeout(() => (toast.value = null), 3000)
}

async function handleSave(invoice) {
  try {
    const saved = await save(invoice)
    editingInvoice.value = null
    activeTab.value = 'history'
    notify(`Invoice ${saved.number || ''} imehifadhiwa!`)
  } catch (e) {
    notify(error.value?.toString() || 'Imeshindwa kuhifadhi', 'error')
  }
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

function newInvoice() {
  editingInvoice.value = null
  activeTab.value = 'create'
}
function editInvoice(inv) {
  editingInvoice.value = inv
  activeTab.value = 'create'
}

function openPayment(inv) {
  currentInvoice.value = inv
  showPayment.value = true
}
async function onPaymentSuccess(payload) {
  try {
    if (currentInvoice.value?.id) {
      const updated = await invoiceService.markPaid(currentInvoice.value.id, payload)
      const idx = invoices.value.findIndex(i => i.id === updated.id)
      if (idx >= 0) invoices.value[idx] = updated
    }
    showPayment.value = false
    notify('Malipo yamefanikiwa!')
  } catch {
    notify('Imeshindwa kusasisha malipo', 'error')
  }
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

const demoInvoice = computed(() => ({
  id: null,
  number: `INV-${new Date().getFullYear()}-${String(Math.floor(Math.random() * 9999)).padStart(4, '0')}`,
  date: new Date().toISOString().slice(0, 10),
  dueDate: new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
  status: 'draft',
  currency: 'TSh',
  from: { name: 'Kampuni Yako Ltd', email: 'info@kampuni.co.tz', phone: '+255 700 000 000', address: 'Dar es Salaam, Tanzania' },
  to: { name: 'Mteja Mfano', email: 'mteja@email.com', phone: '+255 711 111 111', address: 'Arusha, Tanzania' },
  items: [
    { description: 'Huduma ya Ushauri', qty: 1, price: 500000, tax: 0 },
    { description: 'Ufungaji wa Mfumo', qty: 2, price: 250000, tax: 18 },
  ],
  notes: 'Asante kwa kufanya kazi nasi.',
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
    <LandingPage v-if="activeTab === 'landing'" @start="activeTab = 'create'" />

    <!-- APP -->
    <template v-else>
      <header class="bg-white/80 backdrop-blur-lg border-b border-slate-200 sticky top-0 z-40">
        <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="w-11 h-11 rounded-xl bg-gradient-to-br from-brand-600 to-brand-500
                        flex items-center justify-center shadow-lg shadow-brand-500/30">
              <FileText class="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 class="text-xl font-bold text-slate-800">InvoicePro</h1>
              <p class="text-xs text-slate-500">Mfumo wa Kuzalisha Invoice</p>
            </div>
          </div>

          <nav class="flex items-center gap-2 bg-slate-100 p-1 rounded-xl">
            <button @click="activeTab = 'create'"
              :class="['px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2',
                activeTab === 'create' ? 'bg-white text-brand-600 shadow-sm' : 'text-slate-600 hover:text-slate-800']">
              <Plus class="w-4 h-4" /> Tengeneza
            </button>
            <button @click="activeTab = 'history'; load()"
              :class="['px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2',
                activeTab === 'history' ? 'bg-white text-brand-600 shadow-sm' : 'text-slate-600 hover:text-slate-800']">
              <History class="w-4 h-4" /> Historia
              <span v-if="totalCount" class="ml-1 px-2 py-0.5 text-xs rounded-full bg-brand-100 text-brand-700">
                {{ totalCount }}
              </span>
            </button>
          </nav>

          <button v-if="isAuthed" @click="logout"
            class="p-2 rounded-lg hover:bg-red-50 text-slate-500 hover:text-red-600 transition" title="Toka">
            <LogOut class="w-4 h-4" />
          </button>
        </div>
      </header>

      <main class="max-w-7xl mx-auto px-6 py-8">
        <!-- CREATE -->
        <div v-if="activeTab === 'create'" class="grid lg:grid-cols-2 gap-8">
          <div class="card p-6">
            <div class="flex items-center justify-between mb-6">
              <div class="flex items-center gap-2">
                <Sparkles class="w-5 h-5 text-brand-600" />
                <h2 class="text-lg font-bold text-slate-800">
                  {{ editingInvoice ? 'Hariri Invoice' : 'Tengeneza Invoice Mpya' }}
                </h2>
              </div>
              <button @click="showTemplatePicker = true"
                class="text-xs px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 font-semibold text-slate-600">
                Template: {{ selectedTemplate }}
              </button>
            </div>

            <InvoiceForm
              :invoice="editingInvoice"
              :loading="loading"
              @save="handleSave"
              @cancel="newInvoice"
            />
          </div>

          <div class="lg:sticky lg:top-24 self-start">
            <div class="card p-4">
              <InvoicePreview
                :invoice="editingInvoice || demoInvoice"
                :template="selectedTemplate"
                @pay="openPayment"
                @sign="openSignature"
                @mobile-sign="openMobileSign"
              />
            </div>
          </div>
        </div>

        <!-- HISTORY -->
        <InvoiceList
          v-else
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

      <!-- MODALS -->
      <PaymentModal v-if="showPayment" :invoice="currentInvoice"
        @close="showPayment = false" @success="onPaymentSuccess" />
      <SignaturePad v-if="showSignature"
        @close="showSignature = false" @saved="onSignatureSaved" />
      <MobileSignModal v-if="showMobileSign" :invoice="currentInvoice"
        @close="showMobileSign = false" @saved="onSignatureSaved" />
      <TemplatePicker v-if="showTemplatePicker" :selected="selectedTemplate"
        @select="(t) => { selectedTemplate = t; showTemplatePicker = false }"
        @close="showTemplatePicker = false" />
    </template>
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateX(20px); }
</style>