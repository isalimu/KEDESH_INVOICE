<script setup>
defineProps({
  modelValue: { type: String, default: 'emerald' },
  templates: { type: Array, required: true },
})
defineEmits(['update:modelValue'])
</script>

<template>
  <div class="rounded-2xl border border-emerald-500/20 bg-[#071310] p-4">
    <div class="mb-3 flex items-center justify-between">
      <div>
        <h3 class="text-sm font-bold text-white">Select a Template</h3>
        <p class="text-[11px] text-emerald-100/60">Bonyeza karatasi yoyote kuhakiki muundo wake papo hapo</p>
      </div>
      <span class="rounded-full bg-amber-400/15 px-2.5 py-0.5 text-[11px] font-semibold text-amber-300">
        {{ templates.length }} Layouts
      </span>
    </div>

    <div class="grid grid-cols-2 gap-3 sm:grid-cols-5">
      <button
        v-for="tpl in templates"
        :key="tpl.id"
        type="button"
        @click="$emit('update:modelValue', tpl.id)"
        class="group relative overflow-hidden rounded-xl border text-left transition"
        :class="modelValue === tpl.id
          ? 'border-emerald-400 ring-2 ring-emerald-400/60'
          : 'border-white/10 hover:border-emerald-400/50'"
      >
        <!-- Mini A4 Sheet -->
        <div class="relative flex h-32 flex-col justify-between bg-white p-2 text-[6px] text-slate-700">
          <!-- Top accent / banner -->
          <div
            class="h-1.5 w-full rounded-sm"
            :style="{ background: tpl.accent }"
          ></div>

          <!-- Header row -->
          <div class="mt-1 flex items-start justify-between">
            <div>
              <div class="text-[8px] font-black tracking-tight" :style="{ color: tpl.primary }">
                {{ tpl.docLabel || 'INVOICE' }}
              </div>
              <div class="mt-0.5 h-1 w-8 rounded bg-slate-200"></div>
            </div>
            <div
              class="flex h-4 w-4 items-center justify-center rounded-full text-[5px] font-bold text-white"
              :style="{ background: tpl.primary }"
            >
              LOGO
            </div>
          </div>

          <!-- Decorative layout variants -->
          <div
            v-if="tpl.layout === 'grid_box'"
            class="my-1 border border-slate-800 p-1"
          >
            <div class="h-1 w-full bg-slate-200"></div>
          </div>

          <div
            v-else-if="tpl.layout === 'banner_dark'"
            class="my-1 rounded-sm px-1.5 py-1 text-white"
            :style="{ background: tpl.primary }"
          >
            <div class="h-1 w-10 rounded bg-white/70"></div>
          </div>

          <div v-else class="my-1 space-y-0.5">
            <div class="h-1.5 w-full rounded-sm" :style="{ background: tpl.tableHead }"></div>
            <div class="h-1 w-full bg-slate-100"></div>
            <div class="h-1 w-4/5 bg-slate-100"></div>
          </div>

          <!-- Footer + signature + wave/ribbon -->
          <div class="relative flex items-end justify-between pt-1">
            <span class="italic text-[6px] text-slate-500">Thank you</span>
            <span class="font-serif italic text-[7px] text-slate-800">Sign</span>
          </div>

          <div
            v-if="tpl.layout === 'wave'"
            class="pointer-events-none absolute inset-x-0 bottom-0 h-3 opacity-80"
            :style="{ background: `linear-gradient(135deg, transparent 40%, ${tpl.accent})` }"
          ></div>
        </div>

        <!-- Label bar -->
        <div class="flex items-center justify-between bg-[#0d221c] px-2 py-1.5">
          <span class="truncate text-[10px] font-semibold text-emerald-50">{{ tpl.name }}</span>
          <span
            v-if="modelValue === tpl.id"
            class="h-2 w-2 rounded-full bg-emerald-400"
          ></span>
        </div>
      </button>
    </div>
  </div>
</template>