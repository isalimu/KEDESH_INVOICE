<script setup>
import { onMounted, ref } from 'vue'

const emit = defineEmits(['save'])
const canvasRef = ref(null)
const drawing = ref(false)
const hasStroke = ref(false)
const penColor = ref('#0f172a')

function getPos(e) {
  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  return {
    x: (e.clientX - rect.left) * scaleX,
    y: (e.clientY - rect.top) * scaleY,
  }
}

function startDraw(e) {
  const ctx = canvasRef.value.getContext('2d')
  const { x, y } = getPos(e)
  ctx.strokeStyle = penColor.value
  ctx.lineWidth = 3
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

function stopDraw() {
  drawing.value = false
}

function clearPad() {
  const canvas = canvasRef.value
  canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height)
  hasStroke.value = false
}

function saveSignature() {
  if (!hasStroke.value) return
  canvasRef.value.toBlob((blob) => {
    if (!blob) return
    const file = new File([blob], 'signature.png', { type: 'image/png' })
    emit('save', file)
  }, 'image/png')
}

onMounted(() => {
  const canvas = canvasRef.value
  canvas.width = 600
  canvas.height = 220
})
</script>

<template>
  <div class="rounded-2xl border border-emerald-500/20 bg-[#071310] p-4">
    <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
      <div>
        <h3 class="text-sm font-bold text-white">Saini Hapa (Simu / Touch)</h3>
        <p class="text-[11px] text-emerald-100/60">Chora sahihi yako kwa kidole au stylus.</p>
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          class="h-6 w-6 rounded-full border border-white/30 bg-slate-900"
          title="Black/Navy Ink"
          @click="penColor = '#0f172a'"
        ></button>
        <button
          type="button"
          class="h-6 w-6 rounded-full border border-white/30 bg-blue-700"
          title="Blue Ink"
          @click="penColor = '#1d4ed8'"
        ></button>
      </div>
    </div>

    <div class="overflow-hidden rounded-xl border border-dashed border-emerald-400/40 bg-white">
      <canvas
        ref="canvasRef"
        class="h-44 w-full touch-none select-none"
        @pointerdown="startDraw"
        @pointermove="draw"
        @pointerup="stopDraw"
        @pointerleave="stopDraw"
        @pointercancel="stopDraw"
      ></canvas>
    </div>

    <div class="mt-3 flex gap-2">
      <button
        type="button"
        class="rounded-xl bg-white/10 px-4 py-2 text-xs font-semibold text-slate-200 hover:bg-white/15"
        @click="clearPad"
      >
        Futa
      </button>
      <button
        type="button"
        class="flex-1 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-40"
        :disabled="!hasStroke"
        @click="saveSignature"
      >
        Tumia Sahihi Hii
      </button>
    </div>
  </div>
</template>