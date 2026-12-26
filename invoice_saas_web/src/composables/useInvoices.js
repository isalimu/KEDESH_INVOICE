import { ref, computed } from 'vue'
import { invoiceService } from '../services/invoiceService'

const invoices = ref([])
const loading = ref(false)
const error = ref(null)

export function useInvoices() {
  async function load(params) {
    loading.value = true
    error.value = null
    try {
      invoices.value = await invoiceService.list(params)
    } catch (e) {
      error.value = e.response?.data?.detail || 'Imeshindwa kupakia invoice'
      console.error(e)
    } finally {
      loading.value = false
    }
  }

  async function save(invoice) {
    loading.value = true
    try {
      const saved = invoice.id
        ? await invoiceService.update(invoice.id, invoice)
        : await invoiceService.create(invoice)

      const idx = invoices.value.findIndex(i => i.id === saved.id)
      if (idx >= 0) invoices.value[idx] = saved
      else invoices.value.unshift(saved)
      return saved
    } catch (e) {
      error.value = e.response?.data || 'Imeshindwa kuhifadhi'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function remove(id) {
    try {
      await invoiceService.remove(id)
      invoices.value = invoices.value.filter(i => i.id !== id)
    } catch (e) {
      error.value = 'Imeshindwa kufuta invoice'
      throw e
    }
  }

  const totalCount = computed(() => invoices.value.length)
  const totalPaid = computed(() =>
    invoices.value.filter(i => i.status === 'paid').reduce((s, i) => s + Number(i.total || 0), 0)
  )
  const totalPending = computed(() =>
    invoices.value.filter(i => i.status !== 'paid').reduce((s, i) => s + Number(i.total || 0), 0)
  )

  return {
    invoices, loading, error,
    load, save, remove,
    totalCount, totalPaid, totalPending,
  }
}