<script setup>
import { reactive, ref, watch, onUnmounted } from 'vue'
import { Smartphone, CheckCircle2, XCircle, Loader2 } from 'lucide-vue-next'
import { paymentService } from '../services/paymentService'

const props = defineProps({
  open: { type: Boolean, default: false },
  invoice: { type: Object, default: null },
  defaultAmount: { type: Number, default: 1000 },
  currency: { type: String, default: 'TZS' },
  submitting: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'pay'])

const form = reactive({
  provider: 'AZAMPAY',
  phone: '',
  plan: 'SINGLE_DOC',
})

const step = ref('form')       // 'form' | 'pending' | 'success' | 'failed'
const error = ref('')
const txRef = ref(null)
const statusMsg = ref('')
let pollTimer = null

watch(() => props.open, (isOpen) => {
  if (isOpen) resetState()
  else stopPolling()
})

onUnmounted(stopPolling)

function resetState() {
  form.provider = 'AZAMPAY'
  form.phone = ''
  form.plan = props.invoice?.id ? 'SINGLE_DOC' : 'PRO_MONTHLY'
  step.value = 'form'
  error.value = ''
  txRef.value = null
  statusMsg.value = ''
  stopPolling()
}

function formatPhone(p) {
  const c = String(p).replace(/\s+/g, '').replace(/^\+/, '')
  if (c.startsWith('0')) return '255' + c.slice(1)
  if (c.startsWith('255')) return c
  return '255' + c
}

function getAmount() {
  if (form.plan === 'PRO_MONTHLY') return 10000
  return props.defaultAmount || 1000
}

async function submitPayment() {
  const cleaned = form.phone.replace(/\s+/g, '')
  if (!/^(\+?255|0)[67]\d{8}$/.test(cleaned)) {
    error.value = 'Weka namba sahihi ya simu ya Tanzania (mf. 07XXXXXXXX).'
    return
  }
  error.value = ''
  step.value = 'pending'
  statusMsg.value = 'Inatuma ombi la malipo kwenye simu yako...'

  try {
    const res = await paymentService.checkout({
      provider: form.provider,
      phone: formatPhone(cleaned),
      plan: form.plan,
      invoiceId: props.invoice?.id || null,
      amount: getAmount(),
    })
    txRef.value = res.reference || res.transaction_id || res.id || `TX-${Date.now()}`
    statusMsg.value = res.message || 'Angalia simu yako. Thibitisha malipo kwenye USSD menu.'

    // Kama ni LIPA_NAMBA → manual confirm
    if (form.provider === 'LIPA_NAMBA') {
      step.value = 'pending'
      statusMsg.value = res.message || 'Lipia kwa namba ya kampuni, kisha bonyeza "Nimekwisha Lipa".'
      return
    }
    // AZAMPAY → anza polling
    startPolling()
  } catch (e) {
    step.value = 'failed'
    error.value = e.response?.data?.detail || e.response?.data?.error || 'Imeshindwa kutuma ombi la malipo. Jaribu tena.'
  }
}

function startPolling() {
  stopPolling()
  pollTimer = setInterval(async () => {
    try {
      const res = await paymentService.checkStatus(txRef.value)
      if (res.status === 'SUCCESS' || res.status === 'success' || res.status === 'PAID') {
        step.value = 'success'
        stopPolling()
        setTimeout(() => emit('pay', {
          reference: txRef.value,
          provider: form.provider,
          phone: formatPhone(form.phone),
          plan: form.plan,
          amount: getAmount(),
        }), 800)
      } else if (res.status === 'FAILED' || res.status === 'failed') {
        step.value = 'failed'
        error.value = res.message || 'Malipo yameshindwa. Jaribu tena.'
        stopPolling()
      }
    } catch (e) { /* endelea polling */ }
  }, 3000)

  setTimeout(() => {
    if (step.value === 'pending') {
      step.value = 'failed'
      error.value = 'Muda wa kuthibitisha umepita. Jaribu tena.'
      stopPolling()
    }
  }, 120000)
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
}

function manualConfirm() {
  step.value = 'success'
  stopPolling()
  emit('pay', {
    reference: txRef.value,
    provider: form.provider,
    phone: formatPhone(form.phone),
    plan: form.plan,
    amount: getAmount(),
  })
}

function close() {
  if (step.value === 'pending') return
  emit('close')
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm" role="dialog" aria-modal="true">
      <div class="w-full max-w-md rounded-3xl border border-emerald-500/30 bg-[#0d1f1a] p-6 text-white shadow-2xl">

        <!-- FORM -->
        <template v-if="step === 'form'">
          <div class="flex items-start justify-between gap-3">
            <div>
              <span class="inline-block rounded-full bg-amber-400/15 px-2.5 py-0.5 text-[11px] font-bold text-amber-300">
                DOWNLOAD LOCKED • PRO UNLOCK
              </span>
              <h2 class="mt-2 text-xl font-extrabold">Lipia Ili Kupakua PDF</h2>
              <p class="text-xs text-emerald-100/70">
                Invoice: <strong class="text-white">{{ invoice?.invoice_number || invoice?.number || '-' }}</strong>
                <span v-if="invoice?.client_name || invoice?.client_detail?.name"> • {{ invoice.client_name || invoice.client_detail.name }}</span>
              </p>
            </div>
            <button type="button" class="rounded-xl bg-white/10 px-3 py-1.5 text-xs font-semibold hover:bg-white/15" @click="close">Funga</button>
          </div>

          <div class="mt-4 rounded-2xl border border-emerald-500/20 bg-[#071310] p-4">
            <div class="flex items-center justify-between text-xs text-emerald-100/70">
              <span>Kifurushi</span>
              <select v-model="form.plan" class="rounded-lg border border-white/15 bg-[#0d221c] px-2 py-1 text-white">
                <option value="SINGLE_DOC">Single Invoice (TZS 1,000)</option>
                <option value="PRO_MONTHLY">Pro Monthly (TZS 10,000)</option>
              </select>
            </div>
            <div class="mt-2 flex items-baseline justify-between">
              <span class="text-xs text-emerald-100/70">Kiasi cha Kulipa</span>
              <span class="text-2xl font-black text-amber-300">{{ currency }} {{ getAmount().toLocaleString() }}</span>
            </div>
          </div>

          <form class="mt-4 space-y-3" @submit.prevent="submitPayment">
            <div>
              <label class="mb-1 block text-xs font-semibold text-emerald-200">Njia ya Malipo</label>
              <div class="grid grid-cols-2 gap-2">
                <button type="button" class="rounded-xl border py-2.5 text-xs font-bold transition"
                  :class="form.provider === 'AZAMPAY' ? 'border-emerald-400 bg-emerald-500/20 text-emerald-200' : 'border-white/10 bg-[#071310] text-slate-300'"
                  @click="form.provider = 'AZAMPAY'">AzamPay (M-Pesa / Tigo / Airtel)</button>
                <button type="button" class="rounded-xl border py-2.5 text-xs font-bold transition"
                  :class="form.provider === 'LIPA_NAMBA' ? 'border-amber-400 bg-amber-400/20 text-amber-200' : 'border-white/10 bg-[#071310] text-slate-300'"
                  @click="form.provider = 'LIPA_NAMBA'">Lipa Namba / Bank</button>
              </div>
            </div>

            <div>
              <label class="mb-1 block text-xs font-semibold text-emerald-200">Namba ya Simu ya Malipo</label>
              <input v-model="form.phone" type="tel" placeholder="07XXXXXXXX"
                class="w-full rounded-xl border border-white/15 bg-[#071310] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400" required />
            </div>

            <p v-if="error" class="rounded-xl bg-rose-500/15 px-3 py-2 text-xs text-rose-300">{{ error }}</p>

            <button type="submit" :disabled="submitting"
              class="w-full rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 py-3 text-sm font-extrabold text-slate-950 shadow-lg shadow-emerald-500/20 disabled:opacity-50">
              {{ submitting ? 'Inatuma...' : 'Lipa Sasa & Pakua PDF' }}
            </button>
          </form>
        </template>

        <!-- PENDING -->
        <template v-else-if="step === 'pending'">
          <div class="text-center py-4">
            <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-emerald-500/20 mb-4">
              <Smartphone class="w-8 h-8 text-emerald-400 animate-pulse" />
            </div>
            <h2 class="text-xl font-extrabold mb-2">Angalia Simu Yako</h2>
            <p class="text-sm text-emerald-100/70 mb-4">{{ statusMsg }}</p>
            <div class="flex items-center justify-center gap-2 text-emerald-400 text-sm">
              <Loader2 class="w-4 h-4 animate-spin" />
              <span>Inasubiri uthibitisho...</span>
            </div>
            <p class="mt-4 text-xs text-emerald-100/50">
              Namba: <strong>{{ form.phone }}</strong><br />
              Kiasi: <strong>{{ currency }} {{ getAmount().toLocaleString() }}</strong>
            </p>
            <div class="mt-6 flex gap-2">
              <button type="button" class="flex-1 rounded-xl bg-white/10 py-2.5 text-xs font-semibold hover:bg-white/15" @click="manualConfirm">
                <CheckCircle2 class="w-4 h-4 inline mr-1" /> Nimekwisha Lipa
              </button>
              <button type="button" class="flex-1 rounded-xl bg-white/10 py-2.5 text-xs font-semibold hover:bg-white/15" @click="step = 'form'; stopPolling()">
                Ghairi
              </button>
            </div>
          </div>
        </template>

        <!-- SUCCESS -->
        <template v-else-if="step === 'success'">
          <div class="text-center py-4">
            <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-emerald-500/20 mb-4">
              <CheckCircle2 class="w-8 h-8 text-emerald-400" />
            </div>
            <h2 class="text-xl font-extrabold mb-2">Malipo Yamefanikiwa!</h2>
            <p class="text-sm text-emerald-100/70 mb-4">Invoice yako imezalishwa. Tafadhali subiri...</p>
            <Loader2 class="w-5 h-5 text-emerald-400 animate-spin mx-auto" />
          </div>
        </template>

        <!-- FAILED -->
        <template v-else-if="step === 'failed'">
          <div class="text-center py-4">
            <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-rose-500/20 mb-4">
              <XCircle class="w-8 h-8 text-rose-400" />
            </div>
            <h2 class="text-xl font-extrabold mb-2">Imeshindwa</h2>
            <p class="text-sm text-rose-300 mb-4">{{ error }}</p>
            <button type="button" class="w-full rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 py-3 text-sm font-extrabold text-slate-950"
              @click="step = 'form'; resetState()">Jaribu Tena</button>
          </div>
        </template>
      </div>
    </div>
  </Teleport>
</template>