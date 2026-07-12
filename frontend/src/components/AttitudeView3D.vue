<script setup>
import { nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import * as THREE from 'three'
import { bodyVectorInPlot, rotationBodyToPlot } from '../lib/attitude.js'
import { usePanelExpand } from '../composables/usePanelExpand.js'

const props = defineProps({
  packet: { type: Object, default: null },
})

const container = ref(null)
let renderer, scene, camera, animId
let bodyGroup, earthGroup, bodyBox, accelArrow, gyroArrow

const C = {
  bg: 0xefeee9,
  bodySide: 0x8a847a,
  bodyTop: 0xb45309,
  bodyBot: 0x4a4742,
  edge: 0x1c1b19,
  refLo: 0xa8a297,
  refMid: 0x7a756c,
  refHi: 0x4a4742,
  accent: 0xb45309,
  accentDim: 0x5c564c,
}

function makeArrow(dir, color, scale = 1) {
  const v = new THREE.Vector3(...dir)
  if (v.lengthSq() < 1e-12) {
    return new THREE.ArrowHelper(new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, 0), 0.01, color)
  }
  const d = v.normalize()
  const origin = new THREE.Vector3(0, 0, 0)
  return new THREE.ArrowHelper(d, origin, scale, color, scale * 0.18, scale * 0.1)
}

function resizeRenderer() {
  if (!container.value || !renderer || !camera) return
  const w = Math.max(container.value.clientWidth, 1)
  const h = Math.max(container.value.clientHeight, 1)
  camera.aspect = w / h
  camera.updateProjectionMatrix()
  renderer.setSize(w, h)
}

usePanelExpand(resizeRenderer)

function initScene() {
  if (!container.value) return

  const w = Math.max(container.value.clientWidth, 1)
  const h = Math.max(container.value.clientHeight || 312, 1)

  scene = new THREE.Scene()
  scene.background = new THREE.Color(C.bg)

  camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 100)
  camera.position.set(3.2, 3.2, 3.2)
  camera.lookAt(0, 0, 0)

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.setSize(w, h)
  container.value.appendChild(renderer.domElement)

  earthGroup = new THREE.Group()
  earthGroup.add(makeArrow([1, 0, 0], C.refLo, 1.4))
  earthGroup.add(makeArrow([0, 1, 0], C.refMid, 1.4))
  earthGroup.add(makeArrow([0, 0, 1], C.refHi, 1.4))
  scene.add(earthGroup)

  bodyGroup = new THREE.Group()
  const geom = new THREE.BoxGeometry(2, 2, 0.4)
  const matSide = new THREE.MeshBasicMaterial({ color: C.bodySide, transparent: true, opacity: 0.7 })
  const matUp = new THREE.MeshBasicMaterial({ color: C.bodyTop, transparent: true, opacity: 0.95 })
  const matDown = new THREE.MeshBasicMaterial({ color: C.bodyBot, transparent: true, opacity: 0.95 })
  bodyBox = new THREE.Mesh(geom, [matSide, matSide, matUp, matDown, matSide, matSide])
  const edges = new THREE.EdgesGeometry(geom)
  const edgeLines = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: C.edge }))
  bodyGroup.add(bodyBox)
  bodyGroup.add(edgeLines)
  scene.add(bodyGroup)

  const loop = () => {
    animId = requestAnimationFrame(loop)
    renderer.render(scene, camera)
  }
  loop()

  // Layout may not be final on first paint
  requestAnimationFrame(resizeRenderer)
}

function updateBody(pkt) {
  if (!bodyGroup || !pkt) return
  const R = rotationBodyToPlot(pkt.qW, pkt.qX, pkt.qY, pkt.qZ)
  const m = new THREE.Matrix4()
  m.set(
    R[0][0], R[0][1], R[0][2], 0,
    R[1][0], R[1][1], R[1][2], 0,
    R[2][0], R[2][1], R[2][2], 0,
    0, 0, 0, 1,
  )
  bodyGroup.setRotationFromMatrix(m)

  if (accelArrow) bodyGroup.remove(accelArrow)
  if (gyroArrow) bodyGroup.remove(gyroArrow)
  const accel = bodyVectorInPlot(R, [pkt.accelG.x, pkt.accelG.y, pkt.accelG.z], 0.5)
  const gyro = bodyVectorInPlot(R, [pkt.gyroDps.x, pkt.gyroDps.y, pkt.gyroDps.z], 0.02)
  accelArrow = makeArrow(accel, C.accent, Math.max(0.3, Math.hypot(...accel)))
  gyroArrow = makeArrow(gyro, C.accentDim, Math.max(0.3, Math.hypot(...gyro)))
  bodyGroup.add(accelArrow)
  bodyGroup.add(gyroArrow)
}

onMounted(async () => {
  await nextTick()
  initScene()
  if (props.packet) updateBody(props.packet)
  window.addEventListener('resize', resizeRenderer)
})

watch(() => props.packet, (pkt) => {
  updateBody(pkt)
  resizeRenderer()
}, { deep: true })

onUnmounted(() => {
  cancelAnimationFrame(animId)
  window.removeEventListener('resize', resizeRenderer)
  if (renderer) {
    renderer.dispose()
    renderer.domElement?.remove()
  }
})
</script>

<template>
  <div class="panel attitude">
    <div class="panel-header">
      <span>Attitude</span>
      <span class="status-pill" :class="packet ? 'live' : 'offline'">
        {{ packet ? `Seq ${packet.seq}` : 'No data' }}
      </span>
    </div>
    <div ref="container" class="attitude-view">
      <p v-if="!packet" class="placeholder">Waiting for telemetry</p>
    </div>
  </div>
</template>

<style scoped>
.attitude {
  display: flex;
  flex-direction: column;
  min-height: calc(var(--panel-header-h) + var(--panel-body-h));
}

.attitude-view {
  position: relative;
  flex: 1;
  height: var(--panel-body-h);
  min-height: var(--panel-body-h);
  border-top: 1px solid var(--line);
  background: var(--surface-2);
  overflow: hidden;
}

.attitude-view :deep(canvas) {
  display: block;
  width: 100% !important;
  height: 100% !important;
}

.placeholder {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: grid;
  place-items: center;
  margin: 0;
  font-size: 0.85rem;
  color: var(--ink-faint);
  pointer-events: none;
}

@media (max-width: 960px) {
  .attitude {
    min-height: 0;
  }

  .attitude-view {
    height: 260px;
    min-height: 260px;
  }
}
</style>
