import { onMounted, onUnmounted } from 'vue'

export function usePanelExpand(resizeFn) {
  function onExpand() {
    setTimeout(resizeFn, 120)
  }

  onMounted(() => {
    window.addEventListener('panel-expand', onExpand)
  })

  onUnmounted(() => {
    window.removeEventListener('panel-expand', onExpand)
  })
}
