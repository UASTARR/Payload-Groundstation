<script setup>
import { computed } from 'vue'

const props = defineProps({
  trail: { type: Array, default: () => [] },
})

const viewBox = '0 0 400 180'
const padding = 20

const plot = computed(() => {
  const pts = props.trail
  if (!pts.length) return null

  const east = pts.map((p) => p.eastM)
  const north = pts.map((p) => p.northM)
  const minE = Math.min(...east, 0)
  const maxE = Math.max(...east, 0)
  const minN = Math.min(...north, 0)
  const maxN = Math.max(...north, 0)
  const spanE = Math.max(maxE - minE, 10)
  const spanN = Math.max(maxN - minN, 10)
  const cx = (minE + maxE) / 2
  const cy = (minN + maxN) / 2
  const scale = Math.min((400 - 2 * padding) / spanE, (180 - 2 * padding) / spanN)

  const toX = (e) => 200 + (e - cx) * scale
  const toY = (n) => 90 - (n - cy) * scale

  const poly = pts.map((p) => `${toX(p.eastM)},${toY(p.northM)}`).join(' ')
  const last = pts[pts.length - 1]
  return {
    poly,
    lastX: toX(last.eastM),
    lastY: toY(last.northM),
    originX: toX(0),
    originY: toY(0),
  }
})
</script>

<template>
  <div class="panel">
    <div class="panel-header">
      <span>Relative track</span>
      <span class="status-pill" :class="trail.length ? 'live' : 'offline'">
        {{ trail.length ? `${trail.length} pts` : 'No data' }}
      </span>
    </div>
    <div class="panel-body chart-wrap">
      <svg v-if="plot" :viewBox="viewBox" class="chart" aria-label="GPS relative track">
        <defs>
          <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
            <path d="M 20 0 L 0 0 0 20" fill="none" stroke="var(--line)" stroke-width="0.5"/>
          </pattern>
        </defs>
        <rect width="400" height="180" fill="url(#grid)" />
        <line x1="0" y1="90" x2="400" y2="90" stroke="var(--line-strong)" stroke-width="1" />
        <line x1="200" y1="0" x2="200" y2="180" stroke="var(--line-strong)" stroke-width="1" />
        <polyline :points="plot.poly" fill="none" stroke="var(--accent)" stroke-width="1.5" opacity="0.9" />
        <rect :x="plot.originX - 3" :y="plot.originY - 3" width="6" height="6" fill="var(--ink-faint)" stroke="var(--ink)" stroke-width="1" />
        <circle :cx="plot.lastX" :cy="plot.lastY" r="4" fill="var(--accent)" stroke="var(--ink)" stroke-width="1" />
      </svg>
      <p v-else class="empty">Waiting for first GPS fix</p>
      <div v-if="plot" class="axis-labels">
        <span>East (m)</span>
        <span>North (m)</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chart-wrap {
  padding: 0.5rem 0.75rem 0.65rem;
}
.chart {
  width: 100%;
  height: 180px;
  display: block;
  background: #fff;
  border: 1px solid var(--line);
}
.empty {
  margin: 2.5rem 0;
  text-align: center;
  font-size: 0.85rem;
  color: var(--ink-faint);
}
.axis-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 0.35rem;
  font-size: 0.72rem;
  color: var(--ink-faint);
}
</style>
