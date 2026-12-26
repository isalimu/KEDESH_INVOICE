<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import api, { API_BASE } from './api'
import TemplatePicker from './components/TemplatePicker.vue'
import MobileSignModal from './components/MobileSignModal.vue'
import PaymentModal from './components/PaymentModal.vue'

const token = ref(localStorage.getItem('access_token') || '')
const authMode = ref('login')
const activeTab = ref('invoice')
const message = ref('')
const errorMsg = ref('')

const authForm = reactive({ username: '', email: '', password: '' })
const billing = ref(null)
const clients = ref([])
const invoices = ref([])

const signingInvoice = ref(null)
const savingSignature = ref(false)
const previewInvoice = ref(null)
const downloadingId = ref(null)

const paymentModal = reactive({
  open: false,
  invoice: null,
  amount: 1000,
  currency: 'TZS',
  submitting: false,
})

const invoiceTemplates = [
  { id: 'emerald', name: 'Emerald Badge', docLabel: 'INVOICE', layout: 'clean', primary: '#059669', accent: 'linear-gradient(90deg,#059669,#f59e0b)', tableHead: '#0f172a' },
  { id: 'corporate', name: 'Navy Banner', docLabel: 'INVOICE', layout: 'banner_dark', primary: '#0f172a', accent: 'linear-gradient(90deg,#0f172a,#1d4ed8)', tableHead: '#1e3a8a' },
  { id: 'minimal', name: 'Minimal Line', docLabel: 'invoice', layout: 'clean', primary: '#18181b', accent: '#18181b', tableHead: '#e4e4e7' },
  { id: 'royal_gold', name: 'Royal Gold', docLabel: 'INVOICE', layout: 'banner_dark', primary: '#78350f', accent: 'linear-gradient(90deg,#1c1917,#d97706,#facc15)', tableHead: '#292524' },
  { id: 'sunset_coral', name: 'Coral Wave', docLabel: 'INVOICE', layout: 'wave', primary: '#e11d48', accent: 'linear-gradient(90deg,#e11d48,#fb923c)', tableHead: '#4c0519' },
  { id: 'ocean_teal', name: 'Ocean Wave', docLabel: 'INVOICE', layout: 'wave', primary: '#0f766e', accent: 'linear-gradient(90deg,#134e4a,#06b6d4)', tableHead: '#042f2e' },
  { id: 'crimson_bold', name: 'Crimson Pro', docLabel: 'INVOICE', layout: 'clean', primary: '#991b1b', accent: 'linear-gradient(90deg,#450a0a,#dc2626)', tableHead: '#450a0a' },
  { id: 'forest_botanical', name: 'Botanical', docLabel: 'INVOICE', layout: 'wave', primary: '#14532d', accent: 'linear-gradient(90deg,#14532d,#65a30d)', tableHead: '#052e16' },
  { id: 'indigo_saas', name: 'Indigo SaaS', docLabel: 'INT-001', layout: 'banner_dark', primary: '#312e81', accent: 'linear-gradient(90deg,#312e81,#8b5cf6)', tableHead: '#1e1b4b' },
  { id: 'monochrome_pro', name: 'Ledger Grid', docLabel: 'INVOICE', layout: 'grid_box', primary: '#000000', accent: '#000000', tableHead: '#000000' },
]

const templateThemes = {
  emerald: { bar: 'bg-gradient-to-r from-emerald-600 via-teal-500 to-amber-500', badge: 'bg-emerald-50 text-emerald-700 ring-emerald-200', thead: 'bg-slate-900 text-emerald-300', total: 'text-emerald-800', headerWrap: 'border-b border-slate-200 pb-5 mb-5', headerSub: 'text-slate-500', wave: '', sheet: '' },
  corporate: { bar: 'bg-gradient-to-r from-slate-900 via-blue-900 to-slate-800', badge: 'bg-blue-50 text-blue-800 ring-blue-200', thead: 'bg-blue-950 text-blue-100', total: 'text-blue-900', headerWrap: 'bg-slate-900 text-white -mx-8 -mt-8 px-8 py-6 mb-6', headerSub: 'text-slate-300', wave: '', sheet: '' },
  minimal: { bar: 'bg-zinc-900', badge: 'bg-zinc-100 text-zinc-800 ring-zinc-300', thead: 'bg-zinc-100 text-zinc-900 border-y border-zinc-900', total: 'text-zinc-900', headerWrap: 'border-b-2 border-zinc-900 pb-5 mb-5', headerSub: 'text-zinc-500', wave: '', sheet: '' },
  royal_gold: { bar: 'bg-gradient-to-r from-stone-900 via-amber-600 to-yellow-400', badge: 'bg-amber-50 text-amber-800 ring-amber-300', thead: 'bg-stone-900 text-amber-300', total: 'text-amber-800', headerWrap: 'bg-stone-950 text-amber-50 -mx-8 -mt-8 px-8 py-6 mb-6', headerSub: 'text-amber-200/75', wave: '', sheet: '' },
  sunset_coral: { bar: 'bg-gradient-to-r from-rose-600 to-orange-400', badge: 'bg-rose-50 text-rose-700 ring-rose-200', thead: 'bg-rose-950 text-orange-200', total: 'text-rose-700', headerWrap: 'border-b-2 border-rose-500/40 pb-5 mb-5', headerSub: 'text-slate-500', wave: 'linear-gradient(135deg, transparent 45%, rgba(225,29,72,0.16), rgba(251,146,60,0.28))', sheet: '' },
  ocean_teal: { bar: 'bg-gradient-to-r from-teal-900 to-cyan-500', badge: 'bg-cyan-50 text-cyan-800 ring-cyan-200', thead: 'bg-teal-950 text-cyan-200', total: 'text-teal-800', headerWrap: 'bg-teal-950 text-white -mx-8 -mt-8 px-8 py-6 mb-6', headerSub: 'text-cyan-100/75', wave: 'linear-gradient(135deg, transparent 45%, rgba(15,118,110,0.14), rgba(6,182,212,0.26))', sheet: '' },
  crimson_bold: { bar: 'bg-gradient-to-r from-red-950 to-rose-600', badge: 'bg-red-50 text-red-800 ring-red-200', thead: 'bg-red-950 text-red-100', total: 'text-red-800', headerWrap: 'border-b-4 border-red-900 pb-5 mb-5', headerSub: 'text-slate-500', wave: '', sheet: '' },
  forest_botanical: { bar: 'bg-gradient-to-r from-green-900 to-lime-600', badge: 'bg-lime-50 text-lime-900 ring-lime-300', thead: 'bg-green-950 text-lime-200', total: 'text-green-900', headerWrap: 'bg-[#f4f7f2] border-b border-green-900/20 -mx-8 -mt-8 px-8 py-6 mb-6', headerSub: 'text-green-900/70', wave: 'linear-gradient(135deg, transparent 45%, rgba(20,83,45,0.12), rgba(101,163,13,0.24))', sheet: '' },
  indigo_saas: { bar: 'bg-gradient-to-r from-indigo-900 to-violet-500', badge: 'bg-indigo-50 text-indigo-700 ring-indigo-200', thead: 'bg-indigo-950 text-violet-200', total: 'text-indigo-800', headerWrap: 'bg-gradient-to-r from-indigo-950 to-violet-900 text-white -mx-8 -mt-8 px-8 py-6 mb-6', headerSub: 'text-indigo-200', wave: '', sheet: '' },
  monochrome_pro: { bar: 'bg-black', badge: 'bg-neutral-100 text-black ring-black/20', thead: 'bg-black text-white', total: 'text-black', headerWrap: 'border-2 border-black p-4 mb-6', headerSub: 'text-neutral-600', wave: '', sheet: 'ring-2 ring-inset ring-black/80' },
}

const company = reactive({
  company_name: 'Kedesh Limited',
  address: 'Kizota, Sokoine Street, Dodoma',
  phone: '+255 700 000 000',
  email: 'billing@kedeshlimited.com',
  tin_number: '',
  payment_details: 'AzamPay / Lipa Namba\nBank Transfer Available',
  default_template: 'emerald',
  logo_url: '',
  stamp_url: '',
  signature_url: '',
})
const files = reactive({ logo: null, stamp: null, signature: null })
const newClient = reactive({ name: '', phone: '', email: '', address: '' })

const invoiceForm = reactive({
  client: '',
  currency: 'TZS',
  tax_rate: 18,
  template_style: 'emerald',
  notes: 'Malipo yafanyike kabla ya tarehe ya mwisho. Asante kwa kuchagua huduma zetu.',
  items: [{ description: 'Social Media Management & Meta Ads', quantity: 1, unit_price: 200000 }],
})

const themeClasses = computed(() => templateThemes[invoiceForm.template_style] || templateThemes.emerald)
const activeTemplateMeta = computed(() => invoiceTemplates.find((t) => t.id === invoiceForm.template_style) || invoiceTemplates[0])
const activeSignatureUrl = computed(() => previewInvoice.value?.signature_url || company.signature_url)
const activeSignerName = computed(() => previewInvoice.value?.signer_name || 'Authorized Stamp & Sign')

const subtotal = computed(() => invoiceForm.items.reduce((sum, i) => sum + Number(i.quantity || 0) * Number(i.unit_price || 0), 0))
const taxAmount = computed(() => (subtotal.value * Number(invoiceForm.tax_rate || 0)) / 100)
const grandTotal = computed(() => subtotal.value + taxAmount.value)

function isInvoicePaid(inv) {
  if (!inv) return false
  if (billing.value?.is_pro_active || billing.value?.plan === 'PRO') return true
  return inv.status === 'PAID' || Boolean(inv.is_paid) || Boolean(inv.paid_at)
}

const isPreviewUnlocked = computed(() => isInvoicePaid(previewInvoice.value))

const mediaUrl = (path) => (!path ? '' : path.startsWith('http') ? path : `${API_BASE}${path}`)

function notify(msg, isError = false) {
  message.value = isError ? '' : msg
  errorMsg.value = isError ? msg : ''
}

async function submitAuth() {
  notify('', false)
  try {
    const endpoint = authMode.value === 'register' ? '/api/auth/register/' : '/api/auth/login/'
    const payload = authMode.value === 'register' ? authForm : { username: authForm.username, password: authForm.password }
    const res = await api.post(endpoint, payload)
    localStorage.setItem('access_token', res.data.access)
    localStorage.setItem('refresh_token', res.data.refresh)
    token.value = res.data.access
    await loadDashboard()
  } catch (e) {
    const detail = e.response?.data ? JSON.stringify(e.response.data) : e.message || 'Imeshindikana kuingia.'
    notify(detail, true)
  }
}

function logout() {
  localStorage.clear()
  token.value = ''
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
  if (compRes.data.default_template) invoiceForm.template_style = compRes.data.default_template
  billing.value = billRes.data
  clients.value = cliRes.data
  invoices.value = invRes.data
  if (clients.value.length && !invoiceForm.client) invoiceForm.client = clients.value[0].id
  if (!previewInvoice.value && invoices.value.length) previewInvoice.value = invoices.value[0]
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
    notify('Branding ya kampuni, logo na mhuri vimehifadhiwa.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Imeshindikana kuhifadhi.'), true)
  }
}

async function setDefaultTemplate() {
  company.default_template = invoiceForm.template_style
  try {
    await api.put('/api/invoices/company/', { default_template: company.default_template })
    notify(`Template "${activeTemplateMeta.value.name}" imewekwa kuwa chaguo-msingi ya kampuni.`)
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Imeshindikana kuhifadhi template.'), true)
  }
}

async function createClient() {
  try {
    const res = await api.post('/api/invoices/clients/', newClient)
    clients.value.push(res.data)
    invoiceForm.client = res.data.id
    Object.assign(newClient, { name: '', phone: '', email: '', address: '' })
    notify('Mteja ameongezwa.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Imeshindikana kuongeza mteja.'), true)
  }
}

function addItem() {
  invoiceForm.items.push({ description: '', quantity: 1, unit_price: 0 })
}

function removeItem(idx) {
  if (invoiceForm.items.length > 1) invoiceForm.items.splice(idx, 1)
}

async function createInvoice() {
  try {
    const res = await api.post('/api/invoices/', invoiceForm)
    invoices.value.unshift(res.data)
    previewInvoice.value = res.data
    const billRes = await api.get('/api/billing/status/')
    billing.value = billRes.data
    notify(`Invoice ${res.data.invoice_number} imehifadhiwa. Lipia ili kuiona na kudownload PDF.`)
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Imeshindikana kutengeneza invoice.'), true)
  }
}

function loadInvoiceToPreview(inv) {
  previewInvoice.value = inv
  invoiceForm.client = inv.client
  invoiceForm.currency = inv.currency || 'TZS'
  invoiceForm.tax_rate = Number(inv.tax_rate || 0)
  invoiceForm.template_style = inv.template_style || 'emerald'
  invoiceForm.notes = inv.notes || ''
  if (Array.isArray(inv.items) && inv.items.length) {
    invoiceForm.items = inv.items.map((i) => ({
      description: i.description,
      quantity: Number(i.quantity),
      unit_price: Number(i.unit_price),
    }))
  }
  activeTab.value = 'invoice'
}

function openSignModal(inv) {
  signingInvoice.value = inv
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
    if (previewInvoice.value?.id === res.data.id) previewInvoice.value = res.data
    notify(`Saini imehifadhiwa kwenye invoice ${res.data.invoice_number}.`)
    signingInvoice.value = null
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Imeshindikana kuhifadhi saini.'), true)
  } finally {
    savingSignature.value = false
  }
}

function openPaymentFor(inv, amount = 1000, currency = 'TZS') {
  paymentModal.invoice = inv
  paymentModal.amount = Number(amount || 1000)
  paymentModal.currency = currency || 'TZS'
  paymentModal.open = true
}

async function downloadPdf(inv) {
  if (!inv?.id) {
    notify('Hifadhi invoice kwanza kabla ya kudownload PDF.', true)
    return
  }

  if (!isInvoicePaid(inv)) {
    openPaymentFor(inv, 1000, inv.currency || 'TZS')
    return
  }

  downloadingId.value = inv.id
  try {
    const res = await api.get(`/api/invoices/${inv.id}/pdf/?mode=download`, { responseType: 'blob' })
    const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
    const a = document.createElement('a')
    a.href = url
    a.download = `${inv.invoice_number}.pdf`
    document.body.appendChild(a)
    a.click()
    a.remove()
    setTimeout(() => URL.revokeObjectURL(url), 60_000)
    notify(`PDF ya ${inv.invoice_number} imepakuliwa.`)
  } catch (e) {
    const statusCode = e.response?.status
    if (statusCode === 402 || statusCode === 403) {
      let data = {}
      try {
        data = JSON.parse(await e.response.data.text())
      } catch {
        data = e.response?.data || {}
      }
      openPaymentFor(inv, data.single_doc_amount || data.amount || 1000, data.currency || 'TZS')
      return
    }
    notify('Imeshindikana kudownload PDF kwa sasa.', true)
  } finally {
    downloadingId.value = null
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
    notify('Ombi la AzamPay limetumwa kwenye simu yako. Thibitisha malipo kisha bonyeza Download PDF.')
  } catch (e) {
    notify(JSON.stringify(e.response?.data || 'Malipo hayajakamilika.'), true)
  } finally {
    paymentModal.submitting = false
  }
}

onMounted(() => {
  if (token.value) loadDashboard().catch(() => logout())
})
</script>

<template>
  <div class="min-h-screen bg-[#071310] text-slate-100">
    <!-- Auth -->
    <div v-if="!token" class="flex min-h-screen items-center justify-center bg-[radial-gradient(circle_at_top,#10b98133,transparent_55%)] p-4">
      <div class="w-full max-w-md rounded-3xl border border-emerald-500/20 bg-[#0d1f1a] p-7 shadow-2xl">
        <div class="inline-flex items-center gap-2 rounded-full border border-amber-400/30 bg-amber-400/10 px-3 py-1 text-xs font-semibold text-amber-300">
          FINTECH INVOICE SUITE
        </div>
        <h1 class="mt-3 text-3xl font-extrabold tracking-tight text-white">Kedesh PayDocs</h1>
        <p class="mt-1 text-sm text-emerald-100/70">Invoice za kitaalamu zenye Logo, Mhuri na Sahihi.</p>

        <div class="mt-5 grid grid-cols-2 gap-2 rounded-2xl bg-[#071310] p-1">
          <button
            class="rounded-xl py-2 text-sm font-semibold transition"
            :class="authMode === 'login' ? 'bg-emerald-500 text-slate-950' : 'text-emerald-100/70'"
            @click="authMode = 'login'"
          >Login</button>
          <button
            class="rounded-xl py-2 text-sm font-semibold transition"
            :class="authMode === 'register' ? 'bg-emerald-500 text-slate-950' : 'text-emerald-100/70'"
            @click="authMode = 'register'"
          >Register</button>
        </div>

        <form class="mt-4 space-y-3" @submit.prevent="submitAuth">
          <input v-model="authForm.username" placeholder="Username" class="w-full rounded-xl border border-emerald-500/20 bg-[#071310] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400" required />
          <input v-if="authMode === 'register'" v-model="authForm.email" type="email" placeholder="Email" class="w-full rounded-xl border border-emerald-500/20 bg-[#071310] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400" />
          <input v-model="authForm.password" type="password" placeholder="Password" class="w-full rounded-xl border border-emerald-500/20 bg-[#071310] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400" required />
          <button class="w-full rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 py-3 text-sm font-bold text-slate-950 shadow-lg shadow-emerald-500/20 hover:opacity-95">
            {{ authMode === 'login' ? 'Ingia Kwenye Mfumo' : 'Fungua Akaunti' }}
          </button>
        </form>
        <p v-if="errorMsg" class="mt-3 rounded-xl bg-rose-500/15 p-2.5 text-xs text-rose-300">{{ errorMsg }}</p>
      </div>
    </div>

    <!-- Workspace -->
    <div v-else class="mx-auto max-w-7xl p-4 md:p-6">
      <header class="no-print mb-6 flex flex-wrap items-center justify-between gap-4 rounded-3xl border border-emerald-500/20 bg-gradient-to-r from-[#0d221c] via-[#0f2b23] to-[#13261d] p-5 shadow-xl">
        <div class="flex items-center gap-3">
          <div class="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-400 to-amber-400 font-black text-slate-950">
            {{ (company.company_name || 'K').slice(0, 2).toUpperCase() }}
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h1 class="text-xl font-extrabold text-white">{{ company.company_name || 'Invoice SaaS' }}</h1>
              <span v-if="billing" class="rounded-full bg-amber-400/15 px-2.5 py-0.5 text-[11px] font-bold text-amber-300 ring-1 ring-amber-400/30">
                {{ billing.plan }}
              </span>
            </div>
            <p v-if="billing" class="text-xs text-emerald-100/70">
              Free invoices: {{ billing.free_invoices_used }}/{{ billing.free_invoices_limit }}
            </p>
          </div>
        </div>

        <div class="flex flex-wrap gap-2">
          <button class="rounded-xl px-4 py-2 text-sm font-semibold transition" :class="activeTab === 'invoice' ? 'bg-emerald-500 text-slate-950' : 'bg-white/5 text-emerald-100 hover:bg-white/10'" @click="activeTab = 'invoice'">Live Builder</button>
          <button class="rounded-xl px-4 py-2 text-sm font-semibold transition" :class="activeTab === 'company' ? 'bg-emerald-500 text-slate-950' : 'bg-white/5 text-emerald-100 hover:bg-white/10'" @click="activeTab = 'company'">Logo & Mhuri</button>
          <button class="rounded-xl px-4 py-2 text-sm font-semibold transition" :class="activeTab === 'history' ? 'bg-emerald-500 text-slate-950' : 'bg-white/5 text-emerald-100 hover:bg-white/10'" @click="activeTab = 'history'">History ({{ invoices.length }})</button>
          <button class="rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-2 text-sm font-semibold text-rose-200 hover:bg-rose-500/20" @click="logout">Logout</button>
        </div>
      </header>

      <div v-if="message" class="no-print mb-4 rounded-2xl border border-emerald-400/30 bg-emerald-500/15 px-4 py-3 text-sm text-emerald-200">{{ message }}</div>
      <div v-if="errorMsg" class="no-print mb-4 rounded-2xl border border-rose-400/30 bg-rose-500/15 px-4 py-3 text-sm text-rose-200">{{ errorMsg }}</div>

      <!-- Company Branding -->
      <div v-if="activeTab === 'company'" class="grid gap-6 md:grid-cols-2">
        <form class="space-y-3 rounded-3xl border border-emerald-500/20 bg-[#0d1f1a] p-6" @submit.prevent="saveCompany">
          <h2 class="text-lg font-bold text-white">Branding ya Kampuni</h2>
          <input v-model="company.company_name" placeholder="Jina la Kampuni" class="w-full rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white" required />
          <div class="grid gap-3 sm:grid-cols-2">
            <input v-model="company.phone" placeholder="Simu" class="rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white" />
            <input v-model="company.email" placeholder="Email" class="rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white" />
          </div>
          <div class="grid gap-3 sm:grid-cols-2">
            <input v-model="company.tin_number" placeholder="TIN Number" class="rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white" />
            <select v-model="company.default_template" class="rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white">
              <option v-for="tpl in invoiceTemplates" :key="tpl.id" :value="tpl.id">Default: {{ tpl.name }}</option>
            </select>
          </div>
          <textarea v-model="company.address" placeholder="Anwani" rows="2" class="w-full rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white"></textarea>
          <textarea v-model="company.payment_details" placeholder="AzamPay / Bank / Lipa Details" rows="2" class="w-full rounded-xl border border-white/10 bg-[#071310] px-3.5 py-2.5 text-sm text-white"></textarea>

          <div class="grid gap-3 sm:grid-cols-3">
            <label class="rounded-xl border border-dashed border-emerald-400/40 p-3 text-xs text-emerald-100">
              Logo (PNG)
              <input type="file" accept="image/*" class="mt-1 block w-full text-[11px]" @change="onFileChange('logo', $event)" />
            </label>
            <label class="rounded-xl border border-dashed border-amber-400/40 p-3 text-xs text-amber-200">
              Mhuri / Stamp
              <input type="file" accept="image/*" class="mt-1 block w-full text-[11px]" @change="onFileChange('stamp', $event)" />
            </label>
            <label class="rounded-xl border border-dashed border-teal-400/40 p-3 text-xs text-teal-200">
              Sahihi / Sign
              <input type="file" accept="image/*" class="mt-1 block w-full text-[11px]" @change="onFileChange('signature', $event)" />
            </label>
          </div>
          <button class="rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400">Hifadhi Branding</button>
        </form>

        <div class="rounded-3xl border border-emerald-500/20 bg-[#0d1f1a] p-6">
          <h2 class="mb-4 text-lg font-bold text-white">Uhakiki wa Logo, Mhuri & Sahihi</h2>
          <div class="grid grid-cols-3 gap-4 text-center text-xs">
            <div class="rounded-2xl bg-white p-4 text-slate-800">
              <img v-if="company.logo_url" :src="company.logo_url" class="mx-auto h-16 object-contain" />
              <div v-else class="flex h-16 items-center justify-center text-slate-400">No Logo</div>
              <p class="mt-2 font-semibold">Logo</p>
            </div>
            <div class="rounded-2xl bg-white p-4 text-slate-800">
              <img v-if="company.stamp_url" :src="company.stamp_url" class="mx-auto h-16 object-contain" />
              <div v-else class="flex h-16 items-center justify-center text-slate-400">No Stamp</div>
              <p class="mt-2 font-semibold">Mhuri</p>
            </div>
            <div class="rounded-2xl bg-white p-4 text-slate-800">
              <img v-if="company.signature_url" :src="company.signature_url" class="mx-auto h-16 object-contain" />
              <div v-else class="flex h-16 items-center justify-center text-slate-400">No Sign</div>
              <p class="mt-2 font-semibold">Sahihi</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Invoice Builder + Template Gallery + Locked/Unlocked A4 Preview -->
      <div v-if="activeTab === 'invoice'" class="space-y-6">
        <div class="no-print">
          <TemplatePicker v-model="invoiceForm.template_style" :templates="invoiceTemplates" />
        </div>

        <div class="grid gap-6 lg:grid-cols-12">
          <div class="no-print space-y-4 rounded-3xl border border-emerald-500/20 bg-[#0d1f1a] p-6 lg:col-span-5">
            <div class="flex items-center justify-between">
              <h2 class="text-base font-bold text-amber-300">1. Ongeza Mteja</h2>
              <button
                type="button"
                class="rounded-lg border border-emerald-400/30 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-semibold text-emerald-200 hover:bg-emerald-500/20"
                @click="setDefaultTemplate"
              >
                Weka {{ activeTemplateMeta.name }} Default
              </button>
            </div>

            <div class="grid gap-2 sm:grid-cols-2">
              <input v-model="newClient.name" placeholder="Jina la Mteja" class="rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-sm text-white" />
              <input v-model="newClient.phone" placeholder="Simu" class="rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-sm text-white" />
            </div>
            <button class="rounded-xl bg-white/10 px-3.5 py-2 text-xs font-semibold text-emerald-200 hover:bg-white/15" @click="createClient">+ Hifadhi Mteja</button>

            <hr class="border-white/10" />
            <h2 class="text-base font-bold text-emerald-300">2. Maelezo ya Invoice</h2>
            <div class="grid gap-2 sm:grid-cols-3">
              <select v-model="invoiceForm.client" class="rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-sm text-white">
                <option value="" disabled>Mteja</option>
                <option v-for="c in clients" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
              <input v-model="invoiceForm.currency" class="rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-sm text-white" />
              <input v-model.number="invoiceForm.tax_rate" type="number" step="0.01" placeholder="VAT %" class="rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-sm text-white" />
            </div>

            <div class="space-y-2">
              <div v-for="(item, idx) in invoiceForm.items" :key="idx" class="grid grid-cols-12 gap-2">
                <input v-model="item.description" placeholder="Huduma / Bidhaa" class="col-span-6 rounded-xl border border-white/10 bg-[#071310] px-2.5 py-2 text-xs text-white" />
                <input v-model.number="item.quantity" type="number" min="1" class="col-span-2 rounded-xl border border-white/10 bg-[#071310] px-2 py-2 text-xs text-white" />
                <input v-model.number="item.unit_price" type="number" min="0" class="col-span-3 rounded-xl border border-white/10 bg-[#071310] px-2 py-2 text-xs text-white" />
                <button class="col-span-1 rounded-lg bg-rose-500/20 text-xs text-rose-200" @click="removeItem(idx)">x</button>
              </div>
              <button class="text-xs font-semibold text-emerald-400" @click="addItem">+ Ongeza Line Item</button>
            </div>

            <textarea v-model="invoiceForm.notes" rows="2" class="w-full rounded-xl border border-white/10 bg-[#071310] px-3 py-2 text-xs text-white"></textarea>

            <div class="flex flex-wrap gap-2 pt-1">
              <button class="flex-1 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 px-4 py-2.5 text-sm font-bold text-slate-950" @click="createInvoice">Hifadhi Invoice</button>
              <button
                type="button"
                class="rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
                :disabled="!previewInvoice || downloadingId === previewInvoice?.id"
                @click="downloadPdf(previewInvoice)"
              >
                {{ downloadingId === previewInvoice?.id ? 'Inapakua...' : 'Download PDF' }}
              </button>
            </div>
          </div>

          <!-- A4 Paper Preview (Locked until paid) -->
          <div class="relative min-h-[520px] overflow-hidden rounded-3xl bg-white text-slate-900 shadow-2xl lg:col-span-7" :class="themeClasses.sheet">
            <div class="h-2.5 w-full" :class="themeClasses.bar"></div>

            <div v-if="!isPreviewUnlocked" class="flex h-[510px] flex-col items-center justify-center bg-slate-950/90 p-8 text-center text-white">
              <span class="rounded-full border border-amber-400/40 bg-amber-400/15 px-3 py-1 text-xs font-bold text-amber-300">
                INVOICE IMEFUNGWA MPAKA MALIPO
              </span>
              <h3 class="mt-4 text-2xl font-black">
                {{ previewInvoice?.invoice_number || 'Preview Imefichwa' }}
              </h3>
              <p class="mt-2 max-w-md text-sm text-slate-300">
                Hujaweza kuona wala kudownload invoice hii mpaka malipo ya AzamPay yathibitishwe.
              </p>
              <div class="mt-6 flex flex-wrap justify-center gap-3">
                <button
                  type="button"
                  class="rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400"
                  @click="downloadPdf(previewInvoice)"
                >
                  Download PDF (Lipia TZS 1,000)
                </button>
              </div>
            </div>

            <div v-else class="relative p-8">
              <div class="flex items-start justify-between" :class="themeClasses.headerWrap">
                <div>
                  <img v-if="company.logo_url" :src="company.logo_url" class="mb-2 h-14 object-contain" />
                  <h3 class="text-xl font-black">{{ company.company_name }}</h3>
                  <p class="text-xs" :class="themeClasses.headerSub">{{ company.address }}</p>
                  <p class="text-xs" :class="themeClasses.headerSub">{{ company.phone }} • {{ company.email }}</p>
                </div>
                <div class="text-right">
                  <span class="inline-block rounded-full px-3 py-1 text-[11px] font-bold tracking-wider ring-1" :class="themeClasses.badge">
                    {{ activeTemplateMeta.docLabel }}
                  </span>
                  <div v-if="previewInvoice?.invoice_number" class="mt-2 text-xs font-bold">{{ previewInvoice.invoice_number }}</div>
                  <div class="mt-1 text-xs" :class="themeClasses.headerSub">Currency: <strong>{{ invoiceForm.currency }}</strong></div>
                </div>
              </div>

              <table class="mt-6 w-full border-collapse text-sm">
                <thead>
                  <tr class="text-left text-xs uppercase tracking-wider" :class="themeClasses.thead">
                    <th class="rounded-l-lg p-3">Item / Service</th>
                    <th class="p-3">Qty</th>
                    <th class="p-3">Price</th>
                    <th class="rounded-r-lg p-3 text-right">Total</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(item, i) in invoiceForm.items" :key="i" class="border-b border-slate-100">
                    <td class="p-3 font-medium text-slate-800">{{ item.description || '-' }}</td>
                    <td class="p-3 text-slate-600">{{ item.quantity }}</td>
                    <td class="p-3 text-slate-600">{{ Number(item.unit_price).toLocaleString() }}</td>
                    <td class="p-3 text-right font-semibold text-slate-900">{{ (item.quantity * item.unit_price).toLocaleString() }}</td>
                  </tr>
                </tbody>
              </table>

              <div class="mt-5 ml-auto w-72 space-y-2 rounded-2xl bg-slate-50 p-4 text-sm">
                <div class="flex justify-between text-slate-600"><span>Subtotal</span><span>{{ invoiceForm.currency }} {{ subtotal.toLocaleString() }}</span></div>
                <div class="flex justify-between text-slate-600"><span>VAT ({{ invoiceForm.tax_rate }}%)</span><span>{{ invoiceForm.currency }} {{ taxAmount.toLocaleString() }}</span></div>
                <div class="flex justify-between border-t border-slate-200 pt-2 text-base font-black" :class="themeClasses.total">
                  <span>TOTAL DUE</span>
                  <span>{{ invoiceForm.currency }} {{ grandTotal.toLocaleString() }}</span>
                </div>
              </div>

              <div class="mt-8 flex items-end justify-between gap-4 border-t border-slate-200 pt-5 text-xs">
                <div class="max-w-sm whitespace-pre-line text-slate-600">
                  <p class="mb-1 font-bold text-slate-900">Payment Instructions</p>
                  {{ company.payment_details }}
                  <p class="mt-2 italic text-slate-500">{{ invoiceForm.notes }}</p>
                </div>
                <div class="min-w-[160px] text-center">
                  <img v-if="company.stamp_url" :src="company.stamp_url" class="mx-auto h-20 object-contain" />
                  <img v-if="activeSignatureUrl" :src="activeSignatureUrl" class="mx-auto -mt-4 h-12 object-contain" />
                  <div class="mt-1 border-t border-slate-400 pt-1 text-[11px] font-semibold text-slate-700">
                    {{ activeSignerName }}
                  </div>
                  <div v-if="previewInvoice?.signed_at" class="text-[10px] text-slate-400">
                    Signed: {{ new Date(previewInvoice.signed_at).toLocaleString() }}
                  </div>
                </div>
              </div>

              <div
                v-if="themeClasses.wave"
                class="pointer-events-none absolute inset-x-0 bottom-0 h-14"
                :style="{ background: themeClasses.wave }"
              ></div>
            </div>
          </div>
        </div>
      </div>

      <!-- History -->
      <div v-if="activeTab === 'history'" class="rounded-3xl border border-emerald-500/20 bg-[#0d1f1a] p-6">
        <h2 class="mb-4 text-lg font-bold text-white">Invoices Zilizotengenezwa</h2>
        <div class="overflow-x-auto">
          <table class="w-full border-collapse text-sm">
            <thead>
              <tr class="border-b border-white/10 text-left text-xs uppercase text-emerald-300">
                <th class="p-3">Number</th>
                <th class="p-3">Client</th>
                <th class="p-3">Template</th>
                <th class="p-3">Signature</th>
                <th class="p-3">Total</th>
                <th class="p-3">Status</th>
                <th class="p-3">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="inv in invoices" :key="inv.id" class="border-b border-white/5">
                <td class="p-3 font-semibold text-white">{{ inv.invoice_number }}</td>
                <td class="p-3 text-emerald-100/80">{{ inv.client_name }}</td>
                <td class="p-3 text-xs text-emerald-200/80">{{ inv.template_style || 'emerald' }}</td>
                <td class="p-3">
                  <div class="flex items-center gap-2">
                    <img v-if="inv.signature_url" :src="inv.signature_url" alt="Signature" class="h-8 w-16 rounded bg-white object-contain p-0.5" />
                    <span v-else class="text-xs text-slate-400">Bado</span>
                    <span v-if="inv.signer_name" class="text-[11px] text-emerald-200/80">{{ inv.signer_name }}</span>
                  </div>
                </td>
                <td class="p-3 font-bold text-amber-300">{{ inv.currency }} {{ inv.total }}</td>
                <td class="p-3">
                  <span class="rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="isInvoicePaid(inv) ? 'bg-emerald-500/20 text-emerald-300' : 'bg-amber-500/20 text-amber-300'">
                    {{ isInvoicePaid(inv) ? 'PAID' : inv.status }}
                  </span>
                </td>
                <td class="p-3">
                  <div class="flex flex-wrap gap-2">
                    <button
                      type="button"
                      class="rounded-lg border border-white/20 bg-white/10 px-3 py-1.5 text-xs font-semibold text-white hover:bg-white/15"
                      @click="loadInvoiceToPreview(inv)"
                    >
                      {{ isInvoicePaid(inv) ? 'Hakiki' : 'Imefungwa' }}
                    </button>
                    <button
                      type="button"
                      class="rounded-lg border border-amber-400/40 bg-amber-400/15 px-3 py-1.5 text-xs font-bold text-amber-200 hover:bg-amber-400/25"
                      @click="openSignModal(inv)"
                    >
                      {{ inv.signature ? 'Saini Upya' : 'Saini (Simu)' }}
                    </button>
                    <button
                      type="button"
                      class="rounded-lg bg-emerald-500 px-3 py-1.5 text-xs font-bold text-slate-950"
                      :disabled="downloadingId === inv.id"
                      @click="downloadPdf(inv)"
                    >
                      {{ downloadingId === inv.id ? 'Inapakua...' : 'Download PDF' }}
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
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