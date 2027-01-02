<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'

const emit = defineEmits(['success', 'error'])
const buttonEl = ref(null)
const loading = ref(false)
const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID || ''

function loadGsiScript() {
  return new Promise((resolve, reject) => {
    if (window.google?.accounts?.id) {
      resolve()
      return
    }
    const existing = document.querySelector('script[data-gsi="true"]')
    if (existing) {
      existing.addEventListener('load', resolve, { once: true })
      existing.addEventListener('error', reject, { once: true })
      return
    }
    const script = document.createElement('script')
    script.src = 'https://accounts.google.com/gsi/client'
    script.async = true
    script.defer = true
    script.dataset.gsi = 'true'
    script.onload = resolve
    script.onerror = reject
    document.head.appendChild(script)
  })
}

async function handleCredentialResponse(response) {
  if (!response?.credential) {
    emit('error', 'Imeshindikana kupata uthibitisho wa Google.')
    return
  }
  loading.value = true
  try {
    const res = await api.post('/api/auth/google/', { credential: response.credential })
    localStorage.setItem('access_token', res.data.access)
    if (res.data.refresh) {
      localStorage.setItem('refresh_token', res.data.refresh)
    }
    emit('success', res.data)
  } catch (e) {
    const detail = e?.response?.data?.detail || 'Imeshindikana kuingia kwa Google.'
    emit('error', detail)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (!clientId) {
    emit('error', 'VITE_GOOGLE_CLIENT_ID haijawekwa kwenye .env.production.')
    return
  }
  try {
    await loadGsiScript()
    window.google.accounts.id.initialize({
      client_id: clientId,
      callback: handleCredentialResponse,
    })
    if (buttonEl.value) {
      window.google.accounts.id.renderButton(buttonEl.value, {
        theme: 'outline',
        size: 'large',
        shape: 'rectangular',
        text: 'signin_with',
        width: 300,
      })
    }
  } catch {
    emit('error', 'Imeshindikana kupakia Google Sign-In.')
  }
})
</script>

<template>
  <div class="flex flex-col items-center justify-center gap-2">
    <div ref="buttonEl"></div>
    <p v-if="loading" class="text-xs font-medium text-slate-500">Inathibitisha akaunti ya Google...</p>
  </div>
</template>