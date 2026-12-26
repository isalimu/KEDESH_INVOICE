<!-- Actions (badilisha sehemu ya mwisho ya form) -->
<div class="flex gap-3">
  <button type="submit" :disabled="loading"
    class="btn-primary flex-1 justify-center disabled:opacity-60 disabled:cursor-not-allowed">
    <Save class="w-4 h-4" />
    {{ loading ? 'Inahifadhi...' : 'Endelea kwenye Malipo →' }}
  </button>
  <button type="button" @click="emit('cancel')" class="btn-secondary">
    <X class="w-4 h-4" /> Ghairi
  </button>
</div>