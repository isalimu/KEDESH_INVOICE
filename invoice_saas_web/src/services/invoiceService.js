import api from '../api'

/**
 * Invoice API service
 * Inatumia axios instance yako (api.js) — auth & refresh ni automatic.
 */
export const invoiceService = {
  // -------- INVOICES --------
  async list(params = {}) {
    const res = await api.get('/api/invoices/', { params })
    // Inasaidia both paginated (results) na plain array
    return res.data.results ?? res.data
  },

  async get(id) {
    const res = await api.get(`/api/invoices/${id}/`)
    return res.data
  },

  async create(payload) {
    const res = await api.post('/api/invoices/', payload)
    return res.data
  },

  async update(id, payload) {
    const res = await api.put(`/api/invoices/${id}/`, payload)
    return res.data
  },

  async remove(id) {
    await api.delete(`/api/invoices/${id}/`)
    return true
  },

  // -------- ACTIONS --------
  async send(id) {
    const res = await api.post(`/api/invoices/${id}/send/`)
    return res.data
  },

  async markPaid(id, paymentData = {}) {
    const res = await api.post(`/api/invoices/${id}/mark-paid/`, paymentData)
    return res.data
  },

  async saveSignature(id, signature) {
    const res = await api.post(`/api/invoices/${id}/signature/`, { signature })
    return res.data
  },

  // -------- PDF --------
  async downloadPdf(id) {
    const res = await api.get(`/api/invoices/${id}/pdf/`, {
      responseType: 'blob',
    })
    return res.data // Blob
  },
}

/**
 * Customers (kama backend ina endpoint hii)
 */
export const customerService = {
  async list(params = {}) {
    const res = await api.get('/api/customers/', { params })
    return res.data.results ?? res.data
  },
  async create(payload) {
    const res = await api.post('/api/customers/', payload)
    return res.data
  },
}

/**
 * Settings za kampuni (logo, jina, n.k.)
 */
export const settingsService = {
  async get() {
    const res = await api.get('/api/settings/')
    return res.data
  },
  async update(payload) {
    const res = await api.put('/api/settings/', payload)
    return res.data
  },
}