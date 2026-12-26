<script setup>
import { reactive, watch, computed, onMounted, ref } from 'vue'
import { Plus, Trash2, Save, X, User, Building2, Calendar, FileText, Settings, Upload } from 'lucide-vue-next'
import { invoiceService } from '../services/invoiceService'

const props = defineProps({
  invoice: { type: Object, default: null },
  template: { type: String, default: 'emerald' },
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['save', 'cancel'])

const company = ref(null)
const clients = ref([])
const showCompanyForm = ref(false)
const showNewClient = ref(false)

// Company form — text fields tu (files ni tofauti)
const companyForm = reactive({
  company_name: '', address: '', phone: '', email: '',
  tin_number: '', payment_details: '', default_template: props.template,
})
// Files (File objects, sio string)
const companyFiles = reactive({
  logo: null,
  stamp: null,
  signature: null,
})

const newClient = reactive({ name: '', phone: '', email: '', address: '' })

const form = reactive({
  id: null,
  client: null,
  invoice_number: '',
  issue_date: new Date().toISOString().slice(0, 10),
  due_date: new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
  currency: 'TZS',
  tax_rate: 0,
  template_style: props.template || 'emerald',
  notes: '',
  status: 'UNPAID',
  items: [{ description: '', quantity: 1, unit_price: 0 }],
})

onMounted(async () => {
  try {
    company.value = await invoiceService.getCompany()
    // ⚠️ Weka text fields TU (files ni URL strings — usiweke kwenye companyForm)
    Object.assign(companyForm, {
      company_name: company.value.company_name || '',
      address: company.value.address || '',
      phone: company.value.phone || '',
      email: company.value.email || '',
      tin_number: company.value.tin_number || '',
      payment_details: company.value.payment_details || '',
      default_template: company.value.default_template || props.template,
    })
    if (!company.value?.company_name) showCompanyForm.value = true
  } catch (e) {
    console.warn('Company haipo bado:', e)
    showCompanyForm.value = true
  }
  try {
    clients.value = await invoiceService.listClients()
  } catch (e) { console.warn(e) }
})

watch(() => props.invoice, (v) => {
  if (v) {
    Object.assign(form, {
      id: v.id,
      client: v.client,
      invoice_number: v.invoice_number || '',
      issue_date: v.issue_date || new Date().toISOString().slice(0, 10),
      due_date: v.due_date || new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
      currency: v.currency || 'TZS',
      tax_rate: Number(v.tax_rate) || 0,
      template_style: v.template_style || props.template,
      notes: v.notes || '',
      status: v.status || 'UNPAID',
      items: (v.items || []).map(it => ({
        description: it.description,
        quantity: Number(it.quantity),
        unit_price: Number(it.unit_price),
      })),
    })
  }
}, { immediate: true })

watch(() => props.template, (t) => { form.template_style = t })

function addItem() { form.items.push({ description: '', quantity: 1, unit_price: 0 }) }
function removeItem(i) { if (form.items.length > 1) form.items.splice(i, 1) }

const subtotal = computed(() =>
  form.items.reduce((s, it) => s + (Number(it.quantity) || 0) * (Number(it.unit_price) || 0), 0)
)
const taxAmount = computed(() => subtotal.value * (Number(form.tax_rate) || 0) / 100)
const total = computed(() => subtotal.value + taxAmount.value)
const fmt = (n) => new Intl.NumberFormat('en-TZ').format(Math.round(n || 0))

function onFileChange(e, key) {
  companyFiles[key] = e.target.files?.[0] || null
}

async function saveCompany() {
  try {
    const payload = {
      ...companyForm,
      default_template: form.template_style,
    }
    // Ongeza files TU kama ni File object
    if (companyFiles.logo instanceof File) payload.logo = companyFiles.logo
    if (companyFiles.stamp instanceof File) payload.stamp = companyFiles.stamp
    if (companyFiles.signature instanceof File) payload.signature = companyFiles.signature

    const c = await invoiceService.updateCompany(payload)
    company.value = c
    showCompanyForm.value = false
    // Reset files
    companyFiles.logo = null
    companyFiles.stamp = null
    companyFiles.signature = null
  } catch (e) {
    const data = e.response?.data
    let msg = 'Imeshindwa kuhifadhi kampuni'
    if (data?.logo) msg = data.logo[0]
    else if (data?.stamp) msg = data.stamp[0]
    else if (data?.signature) msg = data.signature[0]
    else if (data?.detail) msg = data.detail
    else if (typeof data === 'object') msg = JSON.stringify(data)
    alert(msg)
  }
}

async function createClient() {
  try {
    const c = await invoiceService.createClient({ ...newClient })
    clients.value.push(c)
    form.client = c.id
    showNewClient.value = false
    Object.assign(newClient, { name: '', phone: '', email: '', address: '' })
  } catch (e) {
    const status = e.response?.status
    const data = e.response?.data
    let msg = 'Imeshindwa kutengeneza mteja'
    if (status === 404) msg = 'Endpoint haipo. Angalia invoiceService.js.'
    else if (status === 401) msg = 'Session imeisha. Ingia tena.'
    else if (data?.detail) msg = data.detail
    else if (typeof data === 'object') msg = JSON.stringify(data)
    alert(msg)
  }
}

function submit() {
  if (!company.value?.company_name) { alert('Weka taarifa za kampuni kwanza'); showCompanyForm.value = true; return }
  if (!form.client) { alert('Chagua au tengeneza mteja'); return }
  emit('save', {
    ...JSON.parse(JSON.stringify(form)),
    items: form.items.map(it => ({
      description: it.description,
      quantity: Number(it.quantity) || 0,
      unit_price: Number(it.unit_price) || 0,
    })),
  })
}
</script>

<template>
  <form @submit.prevent="submit" class="space-y-6">
    <!-- COMPANY -->
    <div class="p-4 rounded-xl bg-brand-50/50 border border-brand-100">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-bold text-brand-700 flex items-center gap-2">
          <Building2 class="w-4 h-4" /> Kampuni (Company Profile)
        </h3>
        <button type="button" @click="showCompanyForm = !showCompanyForm"
          class="text-xs text-brand-600 hover:text-brand-700 font-semibold flex items-center gap-1">
          <Settings class="w-3 h-3" /> {{ showCompanyForm ? 'Funga' : 'Hariri' }}
        </button>
      </div>

      <div v-if="!showCompanyForm && company?.company_name" class="text-sm space-y-0.5">
        <p class="font-bold text-slate-800">{{ company.company_name }}</p>
        <p class="text-slate-600 text-xs">{{ company.address }}</p>
        <p class="text-slate-600 text-xs">{{ company.phone }} • {{ company.email }}</p>
        <p v-if="company.tin_number" class="text-slate-600 text-xs">TIN: {{ company.tin_number }}</p>
      </div>

      <div v-if="showCompanyForm" class="mt-2 space-y-2 p-3 bg-white rounded-lg border border-brand-100">
        <input v-model="companyForm.company_name" class="input-field" placeholder="Jina la Kampuni" />
        <input v-model="companyForm.address" class="input-field" placeholder="Anuani" />
        <input v-model="companyForm.phone" class="input-field" placeholder="Simu" />
        <input v-model="companyForm.email" class="input-field" placeholder="Email" />
        <input v-model="companyForm.tin_number" class="input-field" placeholder="TIN Number" />
        <textarea v-model="companyForm.payment_details" rows="2" class="input-field resize-none" placeholder="Maelezo ya malipo (benki, M-Pesa...)"></textarea>

        <!-- FILE INPUTS: Logo / Stamp / Signature -->
        <div class="grid grid-cols-3 gap-2 pt-1">
          <div>
            <label class="text-[10px] font-semibold text-slate-600 block mb-1">Logo</label>
            <label class="flex items-center gap-1 px-2 py-1.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 cursor-pointer text-[10px] font-semibold text-slate-600">
              <Upload class="w-3 h-3" />
              <span class="truncate">{{ companyFiles.logo?.name || 'Chagua' }}</span>
              <input type="file" accept="image/*" class="hidden" @change="(e) => onFileChange(e, 'logo')" />
            </label>
          </div>
          <div>
            <label class="text-[10px] font-semibold text-slate-600 block mb-1">Stamp</label>
            <label class="flex items-center gap-1 px-2 py-1.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 cursor-pointer text-[10px] font-semibold text-slate-600">
              <Upload class="w-3 h-3" />
              <span class="truncate">{{ companyFiles.stamp?.name || 'Chagua' }}</span>
              <input type="file" accept="image/*" class="hidden" @change="(e) => onFileChange(e, 'stamp')" />
            </label>
          </div>
          <div>
            <label class="text-[10px] font-semibold text-slate-600 block mb-1">Saini</label>
            <label class="flex items-center gap-1 px-2 py-1.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 cursor-pointer text-[10px] font-semibold text-slate-600">
              <Upload class="w-3 h-3" />
              <span class="truncate">{{ companyFiles.signature?.name || 'Chagua' }}</span>
              <input type="file" accept="image/*" class="hidden" @change="(e) => onFileChange(e, 'signature')" />
            </label>
          </div>
        </div>

        <button type="button" @click="saveCompany" class="btn-primary text-xs py-2 w-full justify-center">
          <Save class="w-3 h-3" /> Hifadhi Kampuni
        </button>
      </div>
    </div>

    <!-- CLIENT -->
    <div class="p-4 rounded-xl bg-slate-50 border border-slate-100">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-bold text-slate-700 flex items-center gap-2">
          <User class="w-4 h-4" /> Mteja (To)
        </h3>
        <button type="button" @click="showNewClient = !showNewClient"
          class="text-xs text-slate-600 hover:text-slate-700 font-semibold flex items-center gap-1">
          <Plus class="w-3 h-3" /> {{ showNewClient ? 'Funga' : 'Mpya' }}
        </button>
      </div>

      <select v-model="form.client" class="input-field mb-2">
        <option :value="null">— Chagua mteja —</option>
        <option v-for="c in clients" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>

      <div v-if="showNewClient" class="mt-2 space-y-2 p-3 bg-white rounded-lg border border-slate-100">
        <input v-model="newClient.name" class="input-field" placeholder="Jina la Mteja" />
        <input v-model="newClient.phone" class="input-field" placeholder="Simu" />
        <input v-model="newClient.email" class="input-field" placeholder="Email" />
        <textarea v-model="newClient.address" rows="2" class="input-field resize-none" placeholder="Anuani"></textarea>
        <button type="button" @click="createClient" class="btn-primary text-xs py-2 w-full justify-center">
          <Save class="w-3 h-3" /> Hifadhi Mteja
        </button>
      </div>
    </div>

    <!-- META -->
    <div class="grid grid-cols-2 gap-4">
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Invoice Number</label>
        <input v-model="form.invoice_number" class="input-field" placeholder="Auto" disabled />
        <p class="text-[10px] text-slate-400 mt-1">Inajazwa na mfumo</p>
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Sarafu</label>
        <select v-model="form.currency" class="input-field">
          <option value="TZS">TZS</option>
          <option value="USD">USD</option>
          <option value="EUR">EUR</option>
        </select>
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 flex items-center gap-1">
          <Calendar class="w-3 h-3" /> Tarehe ya Kutoa
        </label>
        <input v-model="form.issue_date" type="date" class="input-field" />
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 flex items-center gap-1">
          <Calendar class="w-3 h-3" /> Tarehe ya Malipo
        </label>
        <input v-model="form.due_date" type="date" class="input-field" />
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Kodi (%)</label>
        <input v-model.number="form.tax_rate" type="number" min="0" max="100" step="0.5" class="input-field" placeholder="0" />
      </div>
    </div>

    <!-- ITEMS -->
    <div>
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-bold text-slate-700 flex items-center gap-2">
          <FileText class="w-4 h-4" /> Bidhaa / Huduma
        </h3>
        <button type="button" @click="addItem" class="text-sm text-brand-600 hover:text-brand-700 font-semibold flex items-center gap-1">
          <Plus class="w-4 h-4" /> Ongeza
        </button>
      </div>
      <div class="space-y-2">
        <div v-for="(item, i) in form.items" :key="i"
          class="grid grid-cols-12 gap-2 p-3 rounded-xl bg-slate-50 border border-slate-100">
          <input v-model="item.description" class="input-field col-span-12 md:col-span-6" placeholder="Maelezo" />
          <input v-model.number="item.quantity" type="number" min="1" class="input-field col-span-4 md:col-span-2" placeholder="Idadi" />
          <input v-model.number="item.unit_price" type="number" min="0" step="1000" class="input-field col-span-4 md:col-span-3" placeholder="Bei" />
          <button type="button" @click="removeItem(i)"
            class="col-span-4 md:col-span-1 flex items-center justify-center rounded-xl bg-red-50 text-red-600 hover:bg-red-100 transition">
            <Trash2 class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>

    <!-- NOTES -->
    <div>
      <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Maelezo ya Ziada</label>
      <textarea v-model="form.notes" rows="2" class="input-field resize-none" placeholder="Masharti, maelezo..."></textarea>
    </div>

    <!-- TOTALS -->
    <div class="bg-gradient-to-br from-brand-50 to-slate-50 rounded-xl p-4 border border-brand-100 space-y-2">
      <div class="flex justify-between text-sm">
        <span class="text-slate-600">Jumla Ndogo</span>
        <span class="font-semibold text-slate-800">{{ form.currency }} {{ fmt(subtotal) }}</span>
      </div>
      <div class="flex justify-between text-sm">
        <span class="text-slate-600">Kodi ({{ form.tax_rate }}%)</span>
        <span class="font-semibold text-slate-800">{{ form.currency }} {{ fmt(taxAmount) }}</span>
      </div>
      <div class="h-px bg-brand-200 my-2"></div>
      <div class="flex justify-between">
        <span class="font-bold text-slate-800">JUMLA KUU</span>
        <span class="font-extrabold text-lg text-brand-600">{{ form.currency }} {{ fmt(total) }}</span>
      </div>
    </div>

    <!-- ACTIONS -->
    <div class="flex gap-3">
      <button type="submit" :disabled="loading"
        class="btn-primary flex-1 justify-center disabled:opacity-60 disabled:cursor-not-allowed">
        <Save class="w-4 h-4" />
        {{ loading ? 'Inahifadhi...' : 'Endelea kwenye Malipo →' }}
      </button>
      <button type="button" @click="emit('cancel')" class="btn-secondary">
        <X class="w-4 h-4" /> Ghairi
      </button>
    </div>
  </form>
</template>