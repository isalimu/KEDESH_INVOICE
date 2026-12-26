import api from '../api'

export const invoiceService = {
  // ---- COMPANY (moja kwa user — GET/PUT) ----
  async getCompany() {
    const res = await api.get('/api/invoices/company/')
    return res.data
  },

  /**
   * Update company profile — inatumia FormData (multipart)
   * Kwa sababu logo/stamp/signature ni ImageField (zinahitaji File object)
   */
  async updateCompany(payload) {
    const fd = new FormData()

    // Ongeza fields zote za text (isipokuwa files)
    const fileFields = ['logo', 'stamp', 'signature']
    Object.keys(payload).forEach((key) => {
      if (fileFields.includes(key)) return
      const val = payload[key]
      if (val !== null && val !== undefined && val !== '') {
        fd.append(key, val)
      }
    })

    // Ongeza files TU kama ni File object
    if (payload.logo instanceof File) fd.append('logo', payload.logo)
    if (payload.stamp instanceof File) fd.append('stamp', payload.stamp)
    if (payload.signature instanceof File) fd.append('signature', payload.signature)

    const res = await api.put('/api/invoices/company/', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return res.data
  },

  // ---- CLIENTS ----
  async listClients() {
    const res = await api.get('/api/invoices/clients/')
    return res.data.results ?? res.data
  },
  async createClient(payload) {
    const res = await api.post('/api/invoices/clients/', payload)
    return res.data
  },

  // ---- INVOICES ----
  async list() {
    const res = await api.get('/api/invoices/')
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
  },

  // ---- SIGNATURE (multipart) ----
  async uploadSignature(invoiceId, file, signerName = '') {
    const fd = new FormData()
    fd.append('signature', file)
    if (signerName) fd.append('signer_name', signerName)
    const res = await api.post(`/api/invoices/${invoiceId}/signature/`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return res.data
  },

  // ---- PDF (paywall 402) ----
  async downloadPdf(invoiceId, mode = 'download') {
    try {
      const res = await api.get(`/api/invoices/${invoiceId}/pdf/`, {
        params: mode === 'print' ? { mode: 'print', print: '1' } : {},
        responseType: 'blob',
      })
      return { blob: res.data }
    } catch (e) {
      if (e.response?.status === 402) {
        return { paymentRequired: true, details: e.response.data }
      }
      throw e
    }
  },
}