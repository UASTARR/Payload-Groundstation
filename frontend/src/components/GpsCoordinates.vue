<script setup>
import { computed } from 'vue'

const props = defineProps({
  packet: { type: Object, default: null },
  trail: { type: Array, default: () => [] },
})

const GPS_FIX_NAMES = { 0: 'None', 1: '2D', 2: '3D', 3: '3D+DGPS' }

const hasFix = computed(() => props.packet?.gpsFix > 0)

const lat = computed(() => props.packet?.lat ?? null)
const lon = computed(() => props.packet?.lon ?? null)

const latDms = computed(() => (lat.value != null ? toDms(lat.value, true) : null))
const lonDms = computed(() => (lon.value != null ? toDms(lon.value, false) : null))

const relative = computed(() => {
  if (!props.trail?.length) return null
  const last = props.trail[props.trail.length - 1]
  return { east: last.eastM, north: last.northM }
})

function toDms(decimal, isLat) {
  const abs = Math.abs(decimal)
  const deg = Math.floor(abs)
  const minFloat = (abs - deg) * 60
  const min = Math.floor(minFloat)
  const sec = (minFloat - min) * 60
  const hemi = isLat
    ? (decimal >= 0 ? 'N' : 'S')
    : (decimal >= 0 ? 'E' : 'W')
  return `${deg}°${String(min).padStart(2, '0')}'${sec.toFixed(2).padStart(5, '0')}" ${hemi}`
}

function fmtCoord(v, places = 7) {
  if (v == null) return '-'
  return v.toFixed(places)
}
</script>

<template>
  <div class="panel coords">
    <div class="panel-header">
      <span>GPS</span>
      <span class="status-pill" :class="hasFix ? 'live' : 'offline'">
        {{ hasFix ? (GPS_FIX_NAMES[packet.gpsFix] ?? 'Fix') : 'No fix' }}
      </span>
    </div>
    <div class="panel-body grid">
      <div class="row">
        <span class="key">Lat</span>
        <span class="mono-value accent">{{ hasFix ? fmtCoord(lat) : '-' }}</span>
      </div>
      <div class="row">
        <span class="key">Lon</span>
        <span class="mono-value accent">{{ hasFix ? fmtCoord(lon) : '-' }}</span>
      </div>
      <div class="row">
        <span class="key">Lat (DMS)</span>
        <span class="mono-value">{{ latDms ?? '-' }}</span>
      </div>
      <div class="row">
        <span class="key">Lon (DMS)</span>
        <span class="mono-value">{{ lonDms ?? '-' }}</span>
      </div>
      <div class="divider" />
      <div class="row">
        <span class="key">Alt MSL</span>
        <span class="mono-value">{{ hasFix ? `${packet.gpsAltM} m` : '-' }}</span>
      </div>
      <div class="row">
        <span class="key">Satellites</span>
        <span class="mono-value">{{ packet?.gpsSats ?? 0 }}</span>
      </div>
      <div class="row">
        <span class="key">Rel E/N</span>
        <span class="mono-value dim">
          <template v-if="relative">
            E {{ relative.east >= 0 ? '+' : '' }}{{ relative.east.toFixed(1) }} m
            | N {{ relative.north >= 0 ? '+' : '' }}{{ relative.north.toFixed(1) }} m
          </template>
          <template v-else>-</template>
        </span>
      </div>
      <div class="row">
        <span class="key">Trail pts</span>
        <span class="mono-value dim">{{ trail.length }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.coords .grid {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

@media (min-width: 961px) {
  .coords {
    display: flex;
    flex-direction: column;
    height: 100%;
    min-height: calc(var(--panel-header-h) + var(--panel-body-h));
  }

  .coords .grid {
    flex: 1;
    height: var(--panel-body-h);
    min-height: var(--panel-body-h);
  }
}
.row {
  display: grid;
  grid-template-columns: 5.5rem 1fr;
  gap: 0.5rem;
  align-items: baseline;
}
.key {
  font-size: 0.78rem;
  color: var(--ink-faint);
}
.divider {
  height: 1px;
  background: var(--line);
  margin: 0.2rem 0;
}
</style>
