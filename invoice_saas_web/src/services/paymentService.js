import api from '../api'

export const paymentService = {
  /**
   * Anzisha malipo (USSD push / Lipa Namba)
   * POST /api/billing/checkout/
   * Body: { provider, phone, plan, invoice_id, amount }
   */
  async checkout(payload) {
    const res = await api.post('/api/billing/checkout/', {
      provider: payload.provider,        // 'AZAMPAY' | 'LIPA_NAMBA'
      phone: payload.phone,
      plan: payload.plan,                // 'SINGLE_DOC' | 'PRO_MONTHLY'
      invoice_id: payload.invoiceId,
      amount: payload.amount,
    })
    return res.data
    // Expected: { reference, status, message, amount }
  },

  /**
   * Angalia hali (polling)
   * GET /api/billing/payments/{reference}/status/
   */
  async status(reference) {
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