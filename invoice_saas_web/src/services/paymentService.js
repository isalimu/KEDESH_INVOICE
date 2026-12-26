import api from '../api'

export const paymentService = {
  /**
   * Anzisha malipo (USSD push / Lipa Namba)
   * POST /api/billing/checkout/
   */
  async checkout(payload) {
    const res = await api.post('/api/billing/checkout/', {
      provider: payload.provider,
      phone: payload.phone,
      plan: payload.plan,
      invoice_id: payload.invoiceId,
      amount: payload.amount,
    })
    return res.data
  },

  /**
   * AzamPay initiate (kama checkout haitoshi)
   * POST /api/billing/azampay/initiate/
   */
  async azampayInitiate(payload) {
    const res = await api.post('/api/billing/azampay/initiate/', payload)
    return res.data
  },

  /**
   * Billing status ya user
   * GET /api/billing/status/
   */
  async status() {
    const res = await api.get('/api/billing/status/')
    return res.data
  },

  /**
   * Angalia hali ya malipo (polling)
   * GET /api/billing/payments/{ref}/status/
   */
  async checkStatus(reference) {
    const res = await api.get(`/api/billing/payments/${reference}/status/`)
    return res.data
  },

  /**
   * Thibitisha manual
   * POST /api/billing/payments/{reference}/confirm/
   */
  async confirm(reference) {
    const res = await api.post(`/api/billing/payments/${reference}/confirm/`)
    return res.data
  },
}