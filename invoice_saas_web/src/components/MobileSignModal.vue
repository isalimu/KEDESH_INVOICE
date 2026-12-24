<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  invoiceNumber: { type: String, default: '' },
  clientName: { type: String, default: '' },
  initialSignerName: { type: String, default: '' },
  saving: { type: Boolean, default: false },
})

const emit = defineEmits(['close', 'save'])

const canvasRef = ref(null)
const drawing = ref(false)
const hasStroke = ref(false)
const penColor = ref('#0f172a')
const signerName = ref('')

function sizeCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return
  const rect = canvas.getBoundingClientRect()
  const ratio = Math.min(window.devicePixelRatio || 1, 2)
  const w = Math.max(Math.floor(rect.width * ratio), 300)
  const h = Math.max(Math.floor(rect.height * ratio), 180)
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w
    canvas.height = h
  }
}

function getPos(e) {
  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  return {
    x: ((e.clientX - rect.left) / rect.width) * canvas.width,
    y: ((e.clientY - rect.top) / rect.height) * canvas.height,
  }
}

function startDraw(e) {
  const canvas = canvasRef.value
  if (!canvas) return
  canvas.setPointerCapture?.(e.pointerId)
  const ctx = canvas.getContext('2d')
  const { x, y } = getPos(e)
  ctx.strokeStyle = penColor.value
  ctx.lineWidth = Math.max(3, canvas.width / 220)
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.beginPath()
  ctx.moveTo(x, y)
  drawing.value = true
  hasStroke.value = true
}

function draw(e) {
  if (!drawing.value) return
  const ctx = canvasRef.value.getContext('2d')
  const { x, y } = getPos(e)
  ctx.lineTo(x, y)
  ctx.stroke()
}

function stopDraw(e) {
  if (!drawing.value) return
  drawing.value = false
  canvasRef.value?.releasePointerCapture?.(e.pointerId)
}

function clearPad() {
  const canvas = canvasRef.value
  if (!canvas) return
  canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height)
  hasStroke.value = false
}

function submitSignature() {
  if (!hasStroke.value || props.saving) return
  canvasRef.value.toBlob((blob) => {
    if (!blob) return
    const safeNum = (props.invoiceNumber || 'invoice').replace(/[^a-zA-Z0-9_-]/g, '_')
    const file = new File([blob], `${safeNum}-signature.png`, { type: 'image/png' })
    emit('save', { file, signerName: signerName.value.trim() })
  }, 'image/png')
}

function onKeydown(e) {
  if (e.key === 'Escape' && props.open) emit('close')
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      signerName.value = props.initialSignerName || ''
      document.body.style.overflow = 'hidden'
      requestAnimationFrame(() => {
        sizeCanvas()
        clearPad()
      })
    } else {
      document.body.style.overflow = ''
    }
  }
)

onMounted(() => {
  window.addEventListener('resize', sizeCanvas)
  window.addEventListener('keydown', onKeydown)
})

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('resize', sizeCanvas)
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex flex-col bg-[#071310]/95 text-white backdrop-blur-md"
      role="dialog"
      aria-modal="true"
    >
      <div class="flex items-center justify-between border-b border-emerald-500/20 bg-[#0d221c] px-4 py-3">
        <div>
          <div class="text-[11px] font-bold uppercase tracking-wider text-amber-300">
            Mobile Invoice Signing
          </div>
          <h2 class="text-sm font-extrabold sm:text-base">
            {{ invoiceNumber }}
            <span v-if="clientName" class="font-normal text-emerald-100/75">• {{ clientName }}</span>
          </h2>
        </div>
        <button
          type="button"
          class="rounded-xl border border-white/15 bg-white/5 px-3.5 py-2 text-xs font-semibold hover:bg-white/10"
          @click="$emit('close')"
        >
          Funga (Esc)
        </button>
      </div>

      <div class="flex flex-1 flex-col justify-between gap-4 p-4 sm:p-6">
        <div class="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <input
              v-model="signerName"
              type="text"
              placeholder="Jina la anayesaini (mf. Israel Gilbert)"
              class="w-full rounded-xl border border-white/15 bg-[#0d1f1a] px-3.5 py-2 text-sm text-white outline-none focus:border-emerald-400 sm:w-80"
            />
            <div class="flex items-center gap-2 text-xs text-emerald-100/75">
              <span>Wino:</span>
              <button
                type="button"
                class="h-7 w-7 rounded-full border-2 bg-[#0f172a]"
                :class="penColor === '#0f172a' ? 'scale-110 border-emerald-400' : 'border-white/30'"
                @click="penColor = '#0f172a'"
              ></button>
              <button
                type="button"
                class="h-7 w-7 rounded-full border-2 bg-[#1d4ed8]"
                :class="penColor === '#1d4ed8' ? 'scale-110 border-emerald-400' : 'border-white/30'"
                @click="penColor = '#1d4ed8'"
              ></button>
              <button
                type="button"
                class="h-7 w-7 rounded-full border-2 bg-[#065f46]"
                :class="penColor === '#065f46' ? 'scale-110 border-emerald-400' : 'border-white/30'"
                @click="penColor = '#065f46'"
              ></button>
            </div>
          </div>

          <div class="relative flex-1 overflow-hidden rounded-2xl border-2 border-dashed border-emerald-400/50 bg-white shadow-2xl">
            <canvas
              ref="canvasRef"
              class="h-full w-full touch-none select-none"
              @pointerdown="startDraw"
              @pointermove="draw"
              @pointerup="stopDraw"
              @pointercancel="stopDraw"
            ></canvas>
            <div class="pointer-events-none absolute inset-x-8 bottom-8 border-b border-slate-300 text-center text-[11px] font-medium text-slate-400">
              Chora sahihi hapa kwa kidole au stylus
            </div>
          </div>
        </div>

        <div class="mx-auto flex w-full max-w-4xl gap-3">
          <button
            type="button"
            class="rounded-2xl border border-white/15 bg-white/10 px-5 py-3.5 text-sm font-semibold text-white hover:bg-white/15"
            @click="clearPad"
          >
            Futa
          </button>
          <button
            type="button"
            class="flex-1 rounded-2xl bg-gradient-to-r from-emerald-500 to-teal-400 px-6 py-3.5 text-sm font-extrabold text-slate-950 shadow-lg shadow-emerald-500/20 disabled:opacity-40"
            :disabled="!hasStroke || saving"
            @click="submitSignature"
          >
            {{ saving ? 'Inahifadhi Saini...' : 'Hifadhi Saini Kwenye Invoice' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>