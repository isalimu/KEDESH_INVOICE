<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  invoice: { type: Object, default: null },
  defaultAmount: { type: Number, default: 15000 },
  currency: { type: String, default: 'TZS' },
  submitting: { type: Boolean, default: false },
})

const emit = defineEmits(['close', 'pay'])

const form = reactive({
  provider: 'AZAMPAY',
  phone: '',
  plan: 'PRO_MONTHLY',
})
const localError = ref('')

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) localError.value = ''
  }
)

function submitPayment() {
  const cleaned = form.phone.replace(/\s+/g, '')
  if (!/^(\+?255|0)[67]\d{8}$/.test(cleaned)) {
    localError.value = 'Weka namba sahihi ya simu ya Tanzania (mf. 07XXXXXXXX).'
    return
  }
  localError.value = ''
  emit('pay', {
    provider: form.provider,
    phone: cleaned,
    plan: form.plan,
    invoiceId: props.invoice?.id || null,
  })
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
    >
      <div class="w-full max-w-md rounded-3xl border border-emerald-500/30 bg-[#0d1f1a] p-6 text-white shadow-2xl">
        <div class="flex items-start justify-between gap-3">
          <div>
            <span class="inline-block rounded-full bg-amber-400/15 px-2.5 py-0.5 text-[11px] font-bold text-amber-300">
              DOWNLOAD LOCKED • PRO UNLOCK
            </span>
            <h2 class="mt-2 text-xl font-extrabold">Lipia Ili Kupakua PDF</h2>
            <p class="text-xs text-emerald-100/70">
              Invoice: <strong class="text-white">{{ invoice?.invoice_number || '-' }}</strong>
              <span v-if="invoice?.client_name"> • {{ invoice.client_name }}</span>
            </p>
          </div>
          <button
            type="button"
            class="rounded-xl bg-white/10 px-3 py-1.5 text-xs font-semibold hover:bg-white/15"
            @click="$emit('close')"
          >
            Funga
          </button>
        </div>

        <div class="mt-4 rounded-2xl border border-emerald-500/20 bg-[#071310] p-4">
          <div class="flex items-center justify-between text-xs text-emerald-100/70">
            <span>Kifurushi</span>
            <select v-model="form.plan" class="rounded-lg border border-white/15 bg-[#0d221c] px-2 py-1 text-white">
              <option value="PRO_MONTHLY">Pro Monthly</option>
              <option value="SINGLE_DOC">Single Invoice Unlock</option>
            </select>
          </div>
          <div class="mt-2 flex items-baseline justify-between">
            <span class="text-xs text-emerald-100/70">Kiasi cha Kulipa</span>
            <span class="text-2xl font-black text-amber-300">
              {{ currency }} {{ Number(defaultAmount).toLocaleString() }}
            </span>
          </div>
        </div>

        <form class="mt-4 space-y-3" @submit.prevent="submitPayment">
          <div>
            <label class="mb-1 block text-xs font-semibold text-emerald-200">Njia ya Malipo</label>
            <div class="grid grid-cols-2 gap-2">
              <button
                type="button"
                class="rounded-xl border py-2.5 text-xs font-bold transition"
                :class="form.provider === 'AZAMPAY' ? 'border-emerald-400 bg-emerald-500/20 text-emerald-200' : 'border-white/10 bg-[#071310] text-slate-300'"
                @click="form.provider = 'AZAMPAY'"
              >
                AzamPay (M-Pesa / Tigo / Airtel)
              </button>
              <button
                type="button"
                class="rounded-xl border py-2.5 text-xs font-bold transition"
                :class="form.provider === 'LIPA_NAMBA' ? 'border-amber-400 bg-amber-400/20 text-amber-200' : 'border-white/10 bg-[#071310] text-slate-300'"
                @click="form.provider = 'LIPA_NAMBA'"
              >
                Lipa Namba / Bank
              </button>
            </div>
          </div>

          <div>
            <label class="mb-1 block text-xs font-semibold text-emerald-200">Namba ya Simu ya Malipo</label>
            <input
              v-model="form.phone"
              type="tel"
              placeholder="07XXXXXXXX"
              class="w-full rounded-xl border border-white/15 bg-[#071310] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400"
              required
            />
          </div>

          <p v-if="localError" class="rounded-xl bg-rose-500/15 px-3 py-2 text-xs text-rose-300">
            {{ localError }}
          </p>

          <button
            type="submit"
            class="w-full rounded-xl bg-gradient-to-r from-emerald-500 to-teal-400 py-3 text-sm font-extrabold text-slate-950 shadow-lg shadow-emerald-500/20 disabled:opacity-50"
            :disabled="submitting"
          >
            {{ submitting ? 'Inatuma Ombi la Malipo...' : 'Lipa Sasa & Pakua PDF' }}
          </button>
        </form>
      </div>
    </div>
  </Teleport>
</template>