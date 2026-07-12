<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { usePanelExpand } from '../composables/usePanelExpand.js'

const props = defineProps({
  trail: { type: Array, default: () => [] },
  packet: { type: Object, default: null },
})

const mapEl = ref(null)
let map = null
let trailLine = null
let currentMarker = null
let originMarker = null

const TILE_URL = 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png'
const TILE_ATTR = '&copy; OSM &copy; CARTO'

function accentIcon() {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 18 18">
      <circle cx="9" cy="9" r="6" fill="#b45309" stroke="#1c1b19" stroke-width="1.5"/>
    </svg>`
  return L.divIcon({
    html: svg,
    className: 'gps-marker',
    iconSize: [18, 18],
    iconAnchor: [9, 9],
  })
}

function grayIcon() {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12">
      <rect x="2" y="2" width="8" height="8" fill="#7a756c" stroke="#1c1b19" stroke-width="1"/>
    </svg>`
  return L.divIcon({
    html: svg,
    className: 'gps-marker-origin',
    iconSize: [12, 12],
    iconAnchor: [6, 6],
  })
}

function initMap() {
  if (!mapEl.value || map) return
  map = L.map(mapEl.value, {
    zoomControl: true,
    attributionControl: true,
  }).setView([39.8283, -98.5795], 4)

  L.tileLayer(TILE_URL, {
    attribution: TILE_ATTR,
    subdomains: 'abcd',
    maxZoom: 19,
  }).addTo(map)
}

function updateMap() {
  if (!map) return

  const pts = props.trail
  const hasFix = props.packet?.gpsFix > 0

  if (trailLine) {
    map.removeLayer(trailLine)
    trailLine = null
  }
  if (currentMarker) {
    map.removeLayer(currentMarker)
    currentMarker = null
  }
  if (originMarker) {
    map.removeLayer(originMarker)
    originMarker = null
  }

  if (!pts.length || !hasFix) return

  const latlngs = pts.map((p) => [p.lat, p.lon])
  trailLine = L.polyline(latlngs, {
    color: '#b45309',
    weight: 2,
    opacity: 0.8,
  }).addTo(map)

  const origin = latlngs[0]
  originMarker = L.marker(origin, { icon: grayIcon() }).addTo(map)

  const current = latlngs[latlngs.length - 1]
  currentMarker = L.marker(current, { icon: accentIcon() }).addTo(map)

  if (latlngs.length === 1) {
    map.setView(current, 16)
  } else {
    map.fitBounds(trailLine.getBounds(), { padding: [32, 32], maxZoom: 17 })
  }
}

onMounted(() => {
  initMap()
  updateMap()
  setTimeout(() => map?.invalidateSize(), 100)
})

watch(() => [props.trail, props.packet], updateMap, { deep: true })

onUnmounted(() => {
  map?.remove()
  map = null
})

usePanelExpand(() => map?.invalidateSize())
</script>

<template>
  <div class="panel map-panel">
    <div class="panel-header">
      <span>Map</span>
      <span class="status-pill" :class="packet?.gpsFix ? 'live' : 'offline'">
        {{ packet?.gpsFix ? 'Tracking' : 'Waiting for fix' }}
      </span>
    </div>
    <div ref="mapEl" class="map-container">
      <div v-if="!packet?.gpsFix" class="map-overlay">
        <span class="overlay-text">No GPS fix yet</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.map-panel {
  display: flex;
  flex-direction: column;
}
.map-container {
  flex: 1;
  position: relative;
  border-top: 1px solid var(--line);
}

@media (min-width: 961px) {
  .map-panel {
    height: 100%;
    min-height: calc(var(--panel-header-h) + var(--panel-body-h));
  }

  .map-container {
    height: var(--panel-body-h);
    min-height: var(--panel-body-h);
  }
}
.map-overlay {
  position: absolute;
  inset: 0;
  z-index: 500;
  display: grid;
  place-items: center;
  background: rgba(233, 231, 226, 0.72);
  pointer-events: none;
}
.overlay-text {
  font-size: 0.85rem;
  color: var(--ink-faint);
  border: 1px solid var(--line);
  padding: 0.45rem 0.7rem;
  background: var(--surface);
}
:deep(.gps-marker),
:deep(.gps-marker-origin) {
  background: none !important;
  border: none !important;
}

@media (max-width: 960px) {
  .map-panel {
    min-height: 0;
  }
  .map-container {
    min-height: 220px;
  }
}
</style>
