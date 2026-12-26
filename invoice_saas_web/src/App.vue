<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import api, { API_BASE } from './api'
import MobileSignModal from './components/MobileSignModal.vue'
import PaymentModal from './components/PaymentModal.vue'

const token = ref(localStorage.getItem('access_token') || '')
const authMode = ref('login')
const activeNav = ref('builder')
const message = ref('')
const errorMsg = ref('')

const authForm = reactive({ username: '', email: '', password: '' })
const billing = ref(null)
const clients = ref([])
const invoices = ref([])
const savedInvoice = ref(null)
const signingInvoice = ref(null)
const savingSignature = ref(false)
const busyAction = ref('')

const paymentModal = reactive({
  open: false,
  invoice: null,
  mode: 'download',
  amount: 1000,
  currency: 'TZS',
  submitting: false,
})

const officeTemplates = [
  { id: 'executive_slate', name: 'Executive Slate', tag: 'B2B / Tenders' },
  { id: 'tax_ledger', name: 'Tax & VAT Ledger', tag: 'Accounting' },
  { id: 'nordic_minimal', name: 'Nordic Minimal', tag: 'Advisory' },
  { id: 'legal_formal', name: 'Legal Formal', tag: 'Retainers' },
]

const company = reactive({
  company_name: 'Kedesh Limited',
  address: 'Plot 14, Sokoine Street, Dodoma',
  phone: '+255 700 000 000',
  email: 'accounts@kedeshlimited.com',
  tin_number: '',
  payment_details: 'AzamPay USSD Push / Lipa Namba\nBank Transfer on Request',
  default_template: 'executive_slate',
  logo_url: '',
  stamp_url: '',
  signature_url: '',
})

const files = reactive({ logo: null, stamp: null, signature: null })
const newClient = reactive({ name: '', phone: '', email: '', address: '' })

const draft = reactive({
  client: '',
  currency: 'TZS',
  tax_rate: 18,
  template_style: 'executive_slate',
  notes: 'Payment is due within 14 days of issue. Please quote the invoice number on transfer.',
  items: [{ description: 'Enterprise System & Retainer Support', quantity: 1, unit_price: 250000 }],
})

const selectedClient = computed(() => clients.value.find((c) => c.id === draft.client) || null)
const subtotal = computed(() =>
  draft.items.reduce((s, i) => s + Number(i.quantity || 0) * Number(i.unit_price || 0), 0)
)
const taxAmount = computed(() => (subtotal.value * Number(draft.tax_rate || 0)) / 100)
const grandTotal = computed(() => subtotal.value + taxAmount.value)

const activeSignatureUrl = computed(
  () => savedInvoice.value?.signature_url || company.signature_url
)
const activeSignerName = computed(
  () => savedInvoice.value?.signer_name || 'Authorized Signatory'
)

const mediaUrl = (path) => (!path ? '' : path.startsWith('http') ? path : `${API_BASE}${path}`)

function notify(msg, isError = false) {
  message.value = isError ? '' : msg
  errorMsg.value = isError ? msg : ''
}

function isInvoicePaid(inv) {
  if (!inv) return false
  if (billing.value?.is_pro_active || billing.value?.plan === 'PRO') return true
  return inv.status === 'PAID' || Boolean(inv.is_paid) || Boolean(inv.paid_at)
}

async function submitAuth() {
  notify('', false)
  try {
    const endpoint = authMode.value === 'register' ? '/api/auth/register/' : '/api/auth/login/'
    const payload =
      authMode.value === 'register'
        ? authForm
        : { username: authForm.username, password: authForm.password }
    const res = await api.post(endpoint, payload)
    localStorage.setItem('access_token', res.data.access)
    localStorage.setItem('refresh_token', res.data.refresh)
    token.value = res.data.access
    await loadDashboard()
  } catch (e) {
    notify(e.response?.data ? JSON.stringify(e.response.data) : 'Authentication failed.', true)
  }
}

function logout() {
  localStorage.clear()
  token.value = ''
  savedInvoice.value = null
}

async function loadDashboard() {
  const [compRes, billRes, cliRes, invRes] = await Promise.all([
    api.get('/api/invoices/company/'),
    api.get('/api/billing/status/'),
    api.get('/api/invoices/clients/'),
    api.get('/api/invoices/'),
  ])
  Object.assign(company, compRes.data)
  company.logo_url = mediaUrl(compRes.data.logo)
  company.stamp_url = mediaUrl(compRes.data.stamp)
  company.signature_url = mediaUrl(compRes.data.signature)
  if (compRes.data.default_template) draft.template_style = compRes.data.default_template
  billing.value = billRes.data
  clients.value = cliRes.data
  invoices.value = invRes.data
  if (clients.value.length && !draft.client) draft.client = clients.value[0].id
  if (!savedInvoice.value && invoices.value.length) savedInvoice.value = invoices.value[0]
}

function onFileChange(key, event) {
  files[key] = event.target.files?.[0] || null
}

async function saveCompany() {
  try {
    const fd = new FormData()
    for (const k of ['company_name', 'address', 'phone', 'email', 'tin_number', 'payment_details', 'default_template']) {
      fd.append(k, company[k] || '')
    }
    if (files.logo) fd.append('logo', files.logo)
    if (files.stamp) fd.append('stamp', files.stamp)
    if (files.signature) fd.append('signature', files.signature)
    const res = await api.put('/api/invoices/company/', fd)
    Object.assign(company, res.data)
    company.logo_url = mediaUrl(res.data.logo)
    company.stamp_url = mediaUrl(res.data.stamp)
    company.signature_url = mediaUrl(res.data.signature)
    notify('Company profile updated.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Failed to save company profile.'), true)
  }
}

async function createClient() {
  try {
    const res = await api.post('/api/invoices/clients/', newClient)
    clients.value.unshift(res.data)
    draft.client = res.data.id
    Object.assign(newClient, { name: '', phone: '', email: '', address: '' })
    notify('Client added.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Failed to add client.'), true)
  }
}

function addItem() {
  draft.items.push({ description: '', quantity: 1, unit_price: 0 })
}

function removeItem(idx) {
  if (draft.items.length > 1) draft.items.splice(idx, 1)
}

async function saveInvoice() {
  try {
    const res = await api.post('/api/invoices/', draft)
    invoices.value.unshift(res.data)
    savedInvoice.value = res.data
    const billRes = await api.get('/api/billing/status/')
    billing.value = billRes.data
    notify(`Invoice ${res.data.invoice_number} saved. Payment is required before PDF download or print.`)
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Failed to save invoice.'), true)
  }
}

function selectInvoice(inv) {
  savedInvoice.value = inv
  draft.client = inv.client
  draft.currency = inv.currency || 'TZS'
  draft.tax_rate = Number(inv.tax_rate || 0)
  draft.template_style = inv.template_style || 'executive_slate'
  draft.notes = inv.notes || ''
  if (Array.isArray(inv.items) && inv.items.length) {
    draft.items = inv.items.map((i) => ({
      description: i.description,
      quantity: Number(i.quantity),
      unit_price: Number(i.unit_price),
    }))
  }
  activeNav.value = 'builder'
}

function openPayGate(inv, mode, amount = 1000, currency = 'TZS') {
  paymentModal.invoice = inv
  paymentModal.mode = mode
  paymentModal.amount = Number(amount || 1000)
  paymentModal.currency = currency || 'TZS'
  paymentModal.open = true
}

async function exportInvoice(inv, mode = 'download') {
  if (!inv?.id) {
    notify('Save the invoice first before downloading or printing.', true)
    return
  }
  if (!isInvoicePaid(inv)) {
    openPayGate(inv, mode, 1000, inv.currency || 'TZS')
    return
  }

  busyAction.value = `${inv.id}:${mode}`
  try {
    const res = await api.get(`/api/invoices/${inv.id}/pdf/?mode=${mode}`, { responseType: 'blob' })
    const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
    if (mode === 'print') {
      const win = window.open(url, '_blank', 'noopener,noreferrer')
      if (win) {
        win.onload = () => win.print()
      } else {
        notify('Allow pop-ups in your browser to print the PDF.', true)
      }
    } else {
      const a = document.createElement('a')
      a.href = url
      a.download = `${inv.invoice_number}.pdf`
      document.body.appendChild(a)
      a.click()
      a.remove()
    }
    setTimeout(() => URL.revokeObjectURL(url), 60_000)
  } catch (e) {
    if (e.response?.status === 402 || e.response?.status === 403) {
      let data = {}
      try {
        data = JSON.parse(await e.response.data.text())
      } catch {
        data = e.response?.data || {}
      }
      openPayGate(
        inv,
        mode,
        data.single_doc_amount || data.amount || 1000,
        data.currency || inv.currency || 'TZS'
      )
      return
    }
    notify('Unable to generate PDF right now.', true)
  } finally {
    busyAction.value = ''
  }
}

async function handlePaymentSubmit(payload) {
  paymentModal.submitting = true
  try {
    await api.post('/api/billing/checkout/', {
      provider: payload.provider,
      phone: payload.phone,
      plan: payload.plan,
      invoice_id: payload.invoiceId,
    })
    paymentModal.open = false
    notify('AzamPay prompt sent. Confirm payment on your phone, then click Download PDF or Print PDF.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Checkout failed.'), true)
  } finally {
    paymentModal.submitting = false
  }
}

async function saveInvoiceSignature({ file, signerName }) {
  if (!signingInvoice.value) return
  savingSignature.value = true
  try {
    const fd = new FormData()
    fd.append('signature', file)
    if (signerName) fd.append('signer_name', signerName)
    const res = await api.post(`/api/invoices/${signingInvoice.value.id}/signature/`, fd)
    const idx = invoices.value.findIndex((i) => i.id === res.data.id)
    if (idx !== -1) invoices.value[idx] = res.data
    if (savedInvoice.value?.id === res.data.id) savedInvoice.value = res.data
    signingInvoice.value = null
    notify('Signature attached.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Failed to save signature.'), true)
  } finally {
    savingSignature.value = false
  }
}

onMounted(() => {
  if (token.value) loadDashboard().catch(() => logout())
})
</script>

<template>
  <div class="min-h-screen bg-slate-100 text-slate-900">
    <!-- Auth -->
    <div v-if="!token" class="flex min-h-screen items-center justify-center p-4">
      <div class="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-7 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-widest text-slate-500">Kedesh PayDocs</p>
        <h1 class="mt-1 text-2xl font-bold text-slate-900">Corporate Billing</h1>

        <div class="mt-5 grid grid-cols-2 rounded-lg bg-slate-100 p-1 text-xs font-semibold">
          <button
            class="rounded-md py-2"
            :class="authMode === 'login' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
            @click="authMode = 'login'"
          >Sign In</button>
          <button
            class="rounded-md py-2"
            :class="authMode === 'register' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'"
            @click="authMode = 'register'"
          >Register</button>
        </div>

        <form class="mt-4 space-y-3" @submit.prevent="submitAuth">
          <input v-model="authForm.username" placeholder="Username" class="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm" required />
          <input v-if="authMode === 'register'" v-model="authForm.email" type="email" placeholder="Work Email" class="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm" />
          <input v-model="authForm.password" type="password" placeholder="Password" class="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm" required />
          <button class="w-full rounded-lg bg-slate-900 py-2.5 text-sm font-semibold text-white hover:bg-slate-800">
            {{ authMode === 'login' ? 'Continue' : 'Create Account' }}
          </button>
        </form>
        <p v-if="errorMsg" class="mt-3 rounded-lg bg-rose-50 p-2.5 text-xs text-rose-700">{{ errorMsg }}</p>
      </div>
    </div>

    <!-- Shell -->
    <div v-else class="flex min-h-screen">
      <aside class="no-print hidden w-60 flex-col border-r border-slate-200 bg-white p-5 md:flex">
        <div class="border-b border-slate-100 pb-4">
          <p class="text-[11px] font-semibold uppercase tracking-widest text-slate-400">Workspace</p>
          <h2 class="mt-1 truncate text-base font-bold text-slate-900">{{ company.company_name }}</h2>
          <p v-if="billing" class="mt-1 text-xs text-slate-500">Plan: {{ billing.plan }}</p>
        </div>

        <nav class="mt-5 space-y-1 text-sm font-medium">
          <button
            class="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left"
            :class="activeNav === 'builder' ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-50'"
            @click="activeNav = 'builder'"
          >
            <span>Invoice Builder</span>
          </button>
          <button
            class="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left"
            :class="activeNav === 'documents' ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-50'"
            @click="activeNav = 'documents'"
          >
            <span>Documents</span>
            <span class="rounded bg-slate-100 px-1.5 py-0.5 text-xs text-slate-700">{{ invoices.length }}</span>
          </button>
          <button
            class="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left"
            :class="activeNav === 'company' ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-50'"
            @click="activeNav = 'company'"
          >
            <span>Company & Stamp</span>
          </button>
        </nav>

        <div class="mt-auto rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-600">
          <p class="font-semibold text-slate-900">Export Gate</p>
          <p class="mt-1">TZS 1,000 / invoice or TZS 10,000 / month Pro.</p>
          <button class="mt-3 w-full rounded-lg border border-slate-300 bg-white py-1.5 font-semibold text-slate-700 hover:bg-slate-100" @click="logout">Sign Out</button>
        </div>
      </aside>

      <main class="flex-1 p-5 md:p-8">
        <header class="no-print mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 class="text-xl font-bold text-slate-900">
              {{ activeNav === 'builder' ? 'Invoice Builder' : activeNav === 'documents' ? 'Invoices & Receipts' : 'Company Branding' }}
            </h1>
            <p class="text-xs text-slate-500">
              {{ savedInvoice ? `Active: ${savedInvoice.invoice_number} (${isInvoicePaid(savedInvoice) ? 'PAID' : 'PAYMENT REQUIRED'})` : 'Create a draft invoice to prepare PDF export.' }}
            </p>
          </div>

          <div class="flex flex-wrap items-center gap-2">
            <button
              type="button"
              class="rounded-lg bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
              :disabled="!savedInvoice || busyAction === `${savedInvoice?.id}:download`"
              @click="exportInvoice(savedInvoice, 'download')"
            >
              {{ busyAction === `${savedInvoice?.id}:download` ? 'Downloading...' : 'Download PDF' }}
            </button>
            <button
              type="button"
              class="rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-semibold text-slate-800 hover:bg-slate-50 disabled:opacity-50"
              :disabled="!savedInvoice || busyAction === `${savedInvoice?.id}:print`"
              @click="exportInvoice(savedInvoice, 'print')"
            >
              {{ busyAction === `${savedInvoice?.id}:print` ? 'Preparing...' : 'Print PDF' }}
            </button>
          </div>
        </header>

        <div v-if="message" class="no-print mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-medium text-emerald-800">{{ message }}</div>
        <div v-if="errorMsg" class="no-print mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-medium text-rose-800">{{ errorMsg }}</div>

        <!-- Builder -->
        <div v-if="activeNav === 'builder'" class="grid gap-6 xl:grid-cols-12">
          <section class="no-print space-y-4 rounded-2xl border border-slate-200 bg-white p-5 xl:col-span-5">
            <div>
              <label class="text-xs font-semibold uppercase tracking-wider text-slate-500">Office Layout</label>
              <div class="mt-2 grid grid-cols-2 gap-2">
                <button
                  v-for="t in officeTemplates"
                  :key="t.id"
                  type="button"
                  class="rounded-xl border p-3 text-left transition"
                  :class="draft.template_style === t.id ? 'border-slate-900 bg-slate-900 text-white' : 'border-slate-200 bg-white text-slate-800 hover:border-slate-300'"
                  @click="draft.template_style = t.id"
                >
                  <p class="text-xs font-bold">{{ t.name }}</p>
                  <p class="text-[11px] opacity-70">{{ t.tag }}</p>
                </button>
              </div>
            </div>

            <div class="border-t border-slate-100 pt-4">
              <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-500">Client & Billing Terms</h3>
              <div class="mt-2 grid gap-2 sm:grid-cols-3">
                <select v-model="draft.client" class="col-span-2 rounded-lg border border-slate-300 px-3 py-2 text-xs">
                  <option value="" disabled>Select client</option>
                  <option v-for="c in clients" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
                <input v-model.number="draft.tax_rate" type="number" step="0.01" placeholder="VAT %" class="rounded-lg border border-slate-300 px-3 py-2 text-xs" />
              </div>

              <div class="mt-3 grid gap-2 sm:grid-cols-2">
                <input v-model="newClient.name" placeholder="New client name" class="rounded-lg border border-slate-200 px-3 py-2 text-xs" />
                <button type="button" class="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50" @click="createClient">+ Add Client</button>
              </div>
            </div>

            <div class="space-y-2 border-t border-slate-100 pt-4">
              <h3 class="text-xs font-semibold uppercase tracking-wider text-slate-500">Line Items</h3>
              <div v-for="(item, idx) in draft.items" :key="idx" class="grid grid-cols-12 gap-2">
                <input v-model="item.description" placeholder="Description" class="col-span-6 rounded-lg border border-slate-300 px-2.5 py-2 text-xs" />
                <input v-model.number="item.quantity" type="number" min="1" class="col-span-2 rounded-lg border border-slate-300 px-2 py-2 text-xs" />
                <input v-model.number="item.unit_price" type="number" min="0" class="col-span-3 rounded-lg border border-slate-300 px-2 py-2 text-xs" />
                <button type="button" class="col-span-1 rounded-lg border border-slate-200 text-xs text-slate-500 hover:text-rose-600" @click="removeItem(idx)">×</button>
              </div>
              <button type="button" class="text-xs font-semibold text-slate-700 underline" @click="addItem">+ Add line item</button>
            </div>

            <textarea v-model="draft.notes" rows="2" class="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"></textarea>

            <div class="flex gap-2 pt-2">
              <button type="button" class="flex-1 rounded-lg bg-slate-900 py-2.5 text-xs font-semibold text-white hover:bg-slate-800" @click="saveInvoice">
                Save Draft Invoice
              </button>
              <button type="button" class="rounded-lg border border-slate-300 px-4 py-2.5 text-xs font-semibold text-slate-800 hover:bg-slate-50" @click="exportInvoice(savedInvoice, 'download')">
                Download PDF
              </button>
            </div>
          </section>

          <!-- Full A4 Corporate Sheet -->
          <section class="a4-print-zone xl:col-span-7">
            <div class="a4-viewport">
              <article
                class="a4-sheet"
                :class="{
                  'a4-sheet--ledger': draft.template_style === 'tax_ledger',
                  'a4-sheet--formal': draft.template_style === 'legal_formal',
                }"
              >
                <div>
                  <div
                    v-if="savedInvoice && !isInvoicePaid(savedInvoice)"
                    class="no-print mb-5 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs text-amber-950"
                  >
                    <span>
                      <strong>Locked Draft:</strong> Lipia TZS 1,000 au Pro TZS 10,000 ili kudownload/kuprint PDF rasmi.
                    </span>
                    <button
                      type="button"
                      class="rounded-md bg-slate-900 px-3 py-1.5 font-semibold text-white"
                      @click="openPayGate(savedInvoice, 'download', 1000, savedInvoice.currency)"
                    >
                      Pay & Unlock
                    </button>
                  </div>

                  <div class="flex items-start justify-between border-b-2 border-slate-900 pb-5">
                    <div class="flex items-start gap-3.5">
                      <img v-if="company.logo_url" :src="company.logo_url" alt="Logo" class="h-14 w-14 object-contain" />
                      <div>
                        <h2 class="text-lg font-bold tracking-tight text-slate-900">{{ company.company_name }}</h2>
                        <p class="text-[11px] leading-relaxed text-slate-600">{{ company.address }}</p>
                        <p class="text-[11px] text-slate-600">{{ company.phone }} · {{ company.email }}</p>
                        <p v-if="company.tin_number" class="mt-0.5 text-[11px] font-semibold text-slate-800">TIN: {{ company.tin_number }}</p>
                      </div>
                    </div>

                    <div class="text-right">
                      <p class="text-[11px] font-bold uppercase tracking-[0.2em] text-slate-500">Tax Invoice</p>
                      <p class="mt-1 text-base font-bold tabular-nums text-slate-900">{{ savedInvoice?.invoice_number || 'DRAFT-NEW' }}</p>
                      <p class="mt-1 text-[11px] text-slate-500">Currency: <strong class="text-slate-800">{{ draft.currency }}</strong></p>
                    </div>
                  </div>

                  <div class="mt-5 grid grid-cols-2 gap-6 border-b border-slate-200 pb-5 text-xs">
                    <div>
                      <p class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Bill To</p>
                      <p class="mt-1 text-sm font-bold text-slate-900">{{ selectedClient?.name || savedInvoice?.client_name || 'Client Name' }}</p>
                      <p v-if="selectedClient?.phone" class="text-[11px] text-slate-600">{{ selectedClient.phone }}</p>
                      <p v-if="selectedClient?.email" class="text-[11px] text-slate-600">{{ selectedClient.email }}</p>
                      <p v-if="selectedClient?.address" class="text-[11px] text-slate-600">{{ selectedClient.address }}</p>
                    </div>
                    <div class="space-y-1 text-right text-[11px] text-slate-600">
                      <p>Status: <strong class="text-slate-900">{{ savedInvoice && isInvoicePaid(savedInvoice) ? 'PAID' : 'PENDING PAYMENT' }}</strong></p>
                      <p>VAT Rate: <strong class="tabular-nums text-slate-900">{{ draft.tax_rate }}%</strong></p>
                      <p>Layout: <strong class="text-slate-900">{{ draft.template_style }}</strong></p>
                    </div>
                  </div>

                  <table class="mt-6 w-full border-collapse text-xs">
                    <thead>
                      <tr class="border-y border-slate-900 bg-slate-50 text-left text-[10px] font-bold uppercase tracking-wider text-slate-700">
                        <th class="px-2 py-2.5">Description</th>
                        <th class="w-16 px-2 py-2.5 text-right">Qty</th>
                        <th class="w-28 px-2 py-2.5 text-right">Unit Price</th>
                        <th class="w-28 px-2 py-2.5 text-right">Amount</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-200">
                      <tr v-for="(item, i) in draft.items" :key="i">
                        <td class="px-2 py-3 text-slate-900">{{ item.description || '—' }}</td>
                        <td class="px-2 py-3 text-right tabular-nums text-slate-700">{{ item.quantity }}</td>
                        <td class="px-2 py-3 text-right tabular-nums text-slate-700">{{ Number(item.unit_price).toLocaleString() }}</td>
                        <td class="px-2 py-3 text-right font-semibold tabular-nums text-slate-900">{{ (item.quantity * item.unit_price).toLocaleString() }}</td>
                      </tr>
                    </tbody>
                  </table>

                  <div class="mt-6 flex justify-end">
                    <div class="w-72 space-y-2 border-t border-slate-200 pt-3 text-xs">
                      <div class="flex justify-between text-slate-600"><span>Subtotal</span><span class="tabular-nums">{{ draft.currency }} {{ subtotal.toLocaleString() }}</span></div>
                      <div class="flex justify-between text-slate-600"><span>VAT ({{ draft.tax_rate }}%)</span><span class="tabular-nums">{{ draft.currency }} {{ taxAmount.toLocaleString() }}</span></div>
                      <div class="flex justify-between border-t-2 border-slate-900 pt-2 text-sm font-bold text-slate-900"><span>Total Due</span><span class="tabular-nums">{{ draft.currency }} {{ grandTotal.toLocaleString() }}</span></div>
                    </div>
                  </div>
                </div>

                <div class="mt-10 flex items-end justify-between gap-8 border-t border-slate-200 pt-5 text-[11px] text-slate-600">
                  <div class="max-w-sm whitespace-pre-line">
                    <p class="font-bold uppercase tracking-wider text-slate-900">Payment Instructions</p>
                    <p class="mt-1">{{ company.payment_details }}</p>
                    <p class="mt-2 italic text-slate-500">{{ draft.notes }}</p>
                  </div>
                  <div class="w-48 text-center">
                    <img v-if="company.stamp_url" :src="company.stamp_url" alt="Stamp" class="mx-auto h-16 object-contain opacity-90" />
                    <img v-if="activeSignatureUrl" :src="activeSignatureUrl" alt="Signature" class="mx-auto -mt-3 h-11 object-contain" />
                    <div class="mt-2 border-t border-slate-500 pt-1 font-semibold text-slate-800">{{ activeSignerName }}</div>
                  </div>
                </div>
              </article>
            </div>
          </section>
        </div>

        <!-- Documents -->
        <section v-if="activeNav === 'documents'" class="rounded-2xl border border-slate-200 bg-white p-5">
          <table class="w-full border-collapse text-xs">
            <thead>
              <tr class="border-b border-slate-200 text-left uppercase text-slate-500">
                <th class="py-3">Number</th>
                <th class="py-3">Client</th>
                <th class="py-3">Total</th>
                <th class="py-3">Status</th>
                <th class="py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr v-for="inv in invoices" :key="inv.id">
                <td class="py-3 font-semibold text-slate-900">{{ inv.invoice_number }}</td>
                <td class="py-3 text-slate-600">{{ inv.client_name }}</td>
                <td class="py-3 font-semibold tabular-nums text-slate-900">{{ inv.currency }} {{ inv.total }}</td>
                <td class="py-3">
                  <span class="rounded-full px-2.5 py-0.5 text-[11px] font-semibold" :class="isInvoicePaid(inv) ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-800'">
                    {{ isInvoicePaid(inv) ? 'PAID' : 'UNPAID' }}
                  </span>
                </td>
                <td class="py-3 text-right">
                  <div class="inline-flex gap-2">
                    <button type="button" class="rounded-lg border border-slate-300 px-2.5 py-1 font-semibold text-slate-700" @click="selectInvoice(inv)">Open</button>
                    <button type="button" class="rounded-lg border border-slate-300 px-2.5 py-1 font-semibold text-slate-700" @click="signingInvoice = inv">Sign</button>
                    <button type="button" class="rounded-lg bg-slate-900 px-3 py-1 font-semibold text-white" @click="exportInvoice(inv, 'download')">Download PDF</button>
                    <button type="button" class="rounded-lg border border-slate-300 px-2.5 py-1 font-semibold text-slate-700" @click="exportInvoice(inv, 'print')">Print</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </section>

        <!-- Company Branding -->
        <section v-if="activeNav === 'company'" class="grid gap-6 md:grid-cols-2">
          <form class="space-y-3 rounded-2xl border border-slate-200 bg-white p-6" @submit.prevent="saveCompany">
            <input v-model="company.company_name" placeholder="Company Name" class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm" required />
            <div class="grid gap-3 sm:grid-cols-2">
              <input v-model="company.phone" placeholder="Phone" class="rounded-lg border border-slate-300 px-3.5 py-2 text-sm" />
              <input v-model="company.email" placeholder="Email" class="rounded-lg border border-slate-300 px-3.5 py-2 text-sm" />
            </div>
            <input v-model="company.tin_number" placeholder="TIN / Tax ID" class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm" />
            <textarea v-model="company.address" rows="2" placeholder="Address" class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm"></textarea>
            <textarea v-model="company.payment_details" rows="2" placeholder="Payment Details" class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm"></textarea>
            <div class="grid gap-2 text-xs sm:grid-cols-3">
              <label class="rounded-lg border border-dashed border-slate-300 p-2.5">Logo <input type="file" accept="image/*" class="mt-1 w-full" @change="onFileChange('logo', $event)" /></label>
              <label class="rounded-lg border border-dashed border-slate-300 p-2.5">Stamp <input type="file" accept="image/*" class="mt-1 w-full" @change="onFileChange('stamp', $event)" /></label>
              <label class="rounded-lg border border-dashed border-slate-300 p-2.5">Sign <input type="file" accept="image/*" class="mt-1 w-full" @change="onFileChange('signature', $event)" /></label>
            </div>
            <button class="rounded-lg bg-slate-900 px-5 py-2 text-xs font-semibold text-white">Save Branding</button>
          </form>

          <div class="grid grid-cols-3 gap-4 rounded-2xl border border-slate-200 bg-white p-6 text-center text-xs">
            <div class="rounded-xl border border-slate-100 p-4"><img v-if="company.logo_url" :src="company.logo_url" class="mx-auto h-16 object-contain" /><p class="mt-2 font-semibold">Logo</p></div>
            <div class="rounded-xl border border-slate-100 p-4"><img v-if="company.stamp_url" :src="company.stamp_url" class="mx-auto h-16 object-contain" /><p class="mt-2 font-semibold">Stamp</p></div>
            <div class="rounded-xl border border-slate-100 p-4"><img v-if="company.signature_url" :src="company.signature_url" class="mx-auto h-16 object-contain" /><p class="mt-2 font-semibold">Signature</p></div>
          </div>
        </section>
      </main>
    </div>

    <MobileSignModal
      :open="!!signingInvoice"
      :invoice-number="signingInvoice?.invoice_number || ''"
      :client-name="signingInvoice?.client_name || ''"
      :initial-signer-name="signingInvoice?.signer_name || ''"
      :saving="savingSignature"
      @close="signingInvoice = null"
      @save="saveInvoiceSignature"
    />

    <PaymentModal
      :open="paymentModal.open"
      :invoice="paymentModal.invoice"
      :default-amount="paymentModal.amount"
      :currency="paymentModal.currency"
      :submitting="paymentModal.submitting"
      @close="paymentModal.open = false"
      @pay="handlePaymentSubmit"
    />
  </div>
</template>