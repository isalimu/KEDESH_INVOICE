<script setup>
import { reactive, watch, computed } from 'vue'
import { Plus, Trash2, Save, X, User, Building2, Calendar, FileText, Lock } from 'lucide-vue-next'

const props = defineProps({
  invoice: { type: Object, default: null },
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['save', 'cancel'])

const form = reactive({
  id: null,
  number: '',
  date: new Date().toISOString().slice(0, 10),
  dueDate: new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
  status: 'draft',
  currency: 'TSh',
  from: { name: '', email: '', phone: '', address: '' },
  to: { name: '', email: '', phone: '', address: '' },
  items: [{ description: '', qty: 1, price: 0, tax: 0 }],
  notes: '',
})

function resetForm() {
  Object.assign(form, {
    id: null,
    number: `INV-${new Date().getFullYear()}-${String(Math.floor(Math.random() * 9999)).padStart(4, '0')}`,
    date: new Date().toISOString().slice(0, 10),
    dueDate: new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
    status: 'draft',
    currency: 'TSh',
    from: { name: '', email: '', phone: '', address: '' },
    to: { name: '', email: '', phone: '', address: '' },
    items: [{ description: '', qty: 1, price: 0, tax: 0 }],
    notes: '',
  })
}

watch(
  () => props.invoice,
  (v) => {
    if (v) {
      Object.assign(form, {
        id: v.id ?? null,
        number: v.number ?? '',
        date: v.date ?? new Date().toISOString().slice(0, 10),
        dueDate: v.dueDate ?? v.due_date ?? new Date(Date.now() + 14 * 864e5).toISOString().slice(0, 10),
        status: v.status ?? 'draft',
        currency: v.currency ?? 'TSh',
        from: { name: '', email: '', phone: '', address: '', ...(v.from || {}) },
        to: { name: '', email: '', phone: '', address: '', ...(v.to || {}) },
        items: Array.isArray(v.items) && v.items.length
          ? v.items.map(it => ({
              description: it.description ?? '',
              qty: Number(it.qty ?? 1),
              price: Number(it.price ?? 0),
              tax: Number(it.tax ?? 0),
            }))
          : [{ description: '', qty: 1, price: 0, tax: 0 }],
        notes: v.notes ?? '',
      })
    } else {
      resetForm()
    }
  },
  { immediate: true }
)

function addItem() {
  form.items.push({ description: '', qty: 1, price: 0, tax: 0 })
}
function removeItem(i) {
  if (form.items.length > 1) form.items.splice(i, 1)
}

const subtotal = computed(() =>
  form.items.reduce((s, it) => s + (Number(it.qty) || 0) * (Number(it.price) || 0), 0)
)
const taxTotal = computed(() =>
  form.items.reduce((s, it) => {
    const sub = (Number(it.qty) || 0) * (Number(it.price) || 0)
    return s + sub * ((Number(it.tax) || 0) / 100)
  }, 0)
)
const grandTotal = computed(() => subtotal.value + taxTotal.value)

function fmt(n) {
  return new Intl.NumberFormat('en-TZ').format(Math.round(n || 0))
}

function submit() {
  if (!form.number) form.number = `INV-${Date.now()}`
  emit('save', {
    ...JSON.parse(JSON.stringify(form)),
    subtotal: subtotal.value,
    taxTotal: taxTotal.value,
    total: grandTotal.value,
  })
}
</script>

<template>
  <form @submit.prevent="submit" class="space-y-6">
    <!-- Invoice Meta -->
    <div class="grid grid-cols-2 gap-4">
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Namba ya Invoice</label>
        <input v-model="form.number" class="input-field" placeholder="INV-2024-001" />
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Sarafu</label>
        <select v-model="form.currency" class="input-field">
          <option value="TSh">TSh - Tanzania</option>
          <option value="USD">USD - Dollar</option>
          <option value="EUR">EUR - Euro</option>
          <option value="KES">KES - Kenya</option>
        </select>
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 flex items-center gap-1">
          <Calendar class="w-3 h-3" /> Tarehe
        </label>
        <input v-model="form.date" type="date" class="input-field" />
      </div>
      <div>
        <label class="text-xs font-semibold text-slate-600 mb-1.5 flex items-center gap-1">
          <Calendar class="w-3 h-3" /> Tarehe ya Malipo
        </label>
        <input v-model="form.dueDate" type="date" class="input-field" />
      </div>
    </div>

    <!-- From / To -->
    <div class="grid md:grid-cols-2 gap-4">
      <div class="p-4 rounded-xl bg-brand-50/50 border border-brand-100">
        <h3 class="text-sm font-bold text-brand-700 mb-3 flex items-center gap-2">
          <Building2 class="w-4 h-4" /> Kutoka (Kampuni)
        </h3>
        <div class="space-y-3">
          <input v-model="form.from.name" class="input-field" placeholder="Jina la Kampuni" />
          <input v-model="form.from.email" class="input-field" placeholder="Email" />
          <input v-model="form.from.phone" class="input-field" placeholder="Simu" />
          <textarea v-model="form.from.address" rows="2" class="input-field resize-none" placeholder="Anuani"></textarea>
        </div>
      </div>

      <div class="p-4 rounded-xl bg-slate-50 border border-slate-100">
        <h3 class="text-sm font-bold text-slate-700 mb-3 flex items-center gap-2">
          <User class="w-4 h-4" /> Kwa (Mteja)
        </h3>
        <div class="space-y-3">
          <input v-model="form.to.name" class="input-field" placeholder="Jina la Mteja" />
          <input v-model="form.to.email" class="input-field" placeholder="Email" />
          <input v-model="form.to.phone" class="input-field" placeholder="Simu" />
          <textarea v-model="form.to.address" rows="2" class="input-field resize-none" placeholder="Anuani"></textarea>
        </div>
      </div>
    </div>

    <!-- Items -->
    <div>
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-bold text-slate-700 flex items-center gap-2">
          <FileText class="w-4 h-4" /> Bidhaa / Huduma
        </h3>
        <button type="button" @click="addItem"
          class="text-sm text-brand-600 hover:text-brand-700 font-semibold flex items-center gap-1">
          <Plus class="w-4 h-4" /> Ongeza
        </button>
      </div>

      <div class="space-y-2">
        <div v-for="(item, i) in form.items" :key="i"
          class="grid grid-cols-12 gap-2 p-3 rounded-xl bg-slate-50 border border-slate-100">
          <input v-model="item.description" class="input-field col-span-12 md:col-span-5"
            placeholder="Maelezo ya bidhaa/huduma" />
          <input v-model.number="item.qty" type="number" min="1" class="input-field col-span-4 md:col-span-2"
            placeholder="Idadi" />
          <input v-model.number="item.price" type="number" min="0" step="1000"
            class="input-field col-span-4 md:col-span-2" placeholder="Bei" />
          <input v-model.number="item.tax" type="number" min="0" max="100"
            class="input-field col-span-4 md:col-span-2" placeholder="Kodi %" />
          <button type="button" @click="removeItem(i)"
            class="col-span-12 md:col-span-1 flex items-center justify-center rounded-xl bg-red-50 text-red-600 hover:bg-red-100 transition">
            <Trash2 class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>

    <!-- Notes -->
    <div>
      <label class="text-xs font-semibold text-slate-600 mb-1.5 block">Maelezo ya Ziada</label>
      <textarea v-model="form.notes" rows="2" class="input-field resize-none"
        placeholder="Masharti ya malipo, maelezo..."></textarea>
    </div>

    <!-- Totals -->
    <div class="bg-gradient-to-br from-brand-50 to-slate-50 rounded-xl p-4 border border-brand-100 space-y-2">
      <div class="flex justify-between text-sm">
        <span class="text-slate-600">Jumla Ndogo</span>
        <span class="font-semibold text-slate-800">{{ form.currency }} {{ fmt(subtotal) }}</span>
      </div>
      <div class="flex justify-between text-sm">
        <span class="text-slate-600">Kodi (VAT)</span>
        <span class="font-semibold text-slate-800">{{ form.currency }} {{ fmt(taxTotal) }}</span>
      </div>
      <div class="h-px bg-brand-200 my-2"></div>
      <div class="flex justify-between">
        <span class="font-bold text-slate-800">JUMLA KUU</span>
        <span class="font-extrabold text-lg text-brand-600">{{ form.currency }} {{ fmt(grandTotal) }}</span>
      </div>
    </div>

    <!-- Paywall hint -->
    <div class="p-4 rounded-xl bg-amber-50 border border-amber-200 flex items-start gap-3">
      <Lock class="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
      <div class="text-sm">
        <p class="font-bold text-amber-800">Invoice itazalishwa baada ya malipo</p>
        <p class="text-amber-700 text-xs mt-0.5">
          Ukibonyeza "Endelea kwenye Malipo", utapelekwa kwenye ukurasa wa malipo.
          Ukilipa, invoice yako itazalishwa na utaweza kuipakua PDF.
        </p>
      </div>
    </div>

    <!-- Actions -->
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