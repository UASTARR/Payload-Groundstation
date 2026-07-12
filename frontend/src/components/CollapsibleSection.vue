<script setup>
import { onMounted, onUnmounted, provide, ref, watch } from 'vue'

const props = defineProps({
  defaultOpen: { type: Boolean, default: true },
})

const open = ref(props.defaultOpen)
const isMobile = ref(false)
let mq = null

function onMediaChange(e) {
  isMobile.value = e.matches
  if (!e.matches) {
    open.value = true
  }
}

function onHeaderClick(e) {
  if (!isMobile.value) return
  const header = e.target.closest('.panel-header')
  if (!header || !e.currentTarget.contains(header)) return
  open.value = !open.value
}

provide('collapsibleOpen', open)
provide('collapsibleIsMobile', isMobile)

watch(open, (val) => {
  if (val && isMobile.value) {
    window.dispatchEvent(new CustomEvent('panel-expand'))
  }
})

onMounted(() => {
  mq = window.matchMedia('(max-width: 960px)')
  isMobile.value = mq.matches
  mq.addEventListener('change', onMediaChange)
})

onUnmounted(() => {
  mq?.removeEventListener('change', onMediaChange)
})
</script>

<template>
  <div
    class="collapsible-section"
    :class="{ 'is-mobile': isMobile, 'is-collapsed': isMobile && !open }"
    @click="onHeaderClick"
  >
    <slot />
  </div>
</template>

<style scoped>
@media (max-width: 960px) {
  .collapsible-section.is-mobile :deep(.panel-header) {
    cursor: pointer;
    user-select: none;
    position: relative;
    padding-right: 2rem;
  }

  .collapsible-section.is-mobile :deep(.panel-header::after) {
    content: '';
    position: absolute;
    right: 0.75rem;
    top: 50%;
    width: 7px;
    height: 7px;
    border-right: 1.5px solid var(--ink-faint);
    border-bottom: 1.5px solid var(--ink-faint);
    transform: translateY(-65%) rotate(45deg);
    transition: transform 0.15s ease, border-color 0.15s ease;
  }

  .collapsible-section.is-mobile:not(.is-collapsed) :deep(.panel-header::after) {
    transform: translateY(-35%) rotate(-135deg);
    border-color: var(--ink);
  }

  .collapsible-section.is-mobile.is-collapsed :deep(.panel-body),
  .collapsible-section.is-mobile.is-collapsed :deep(.table-wrap),
  .collapsible-section.is-mobile.is-collapsed :deep(.attitude-view),
  .collapsible-section.is-mobile.is-collapsed :deep(.map-container),
  .collapsible-section.is-mobile.is-collapsed :deep(.chart-wrap) {
    display: none;
  }

  .collapsible-section.is-mobile.is-collapsed :deep(.panel-header) {
    border-bottom: none;
  }

  .collapsible-section.is-mobile.is-collapsed :deep(.telemetry) {
    height: auto;
    max-height: none;
  }
}
</style>
