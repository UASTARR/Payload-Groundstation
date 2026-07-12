<script setup>
import { computed } from 'vue'

const props = defineProps({
  snapshot: { type: Object, default: null },
})

const GPS_FIX_NAMES = { 0: 'None', 1: '2D', 2: '3D', 3: '3D+DGPS' }

const linkClass = computed(() => {
  const st = props.snapshot?.status
  if (!st?.connected) return 'offline'
  if (st.stale) return 'stale'
  return 'live'
})

const linkLabel = computed(() => {
  const st = props.snapshot?.status
  if (!st?.connected) return 'Offline'
  if (st.stale) return 'Stale'
  return 'Live'
})

const rows = computed(() => {
  const snap = props.snapshot
  if (!snap) {
    return { sections: [], empty: 'Waiting for backend…' }
  }

  const st = snap.status
  if (!st.connected) {
    return { sections: [], empty: 'Disconnected - select a port and connect' }
  }

  const pkt = snap.packet
  if (!pkt) {
    return { sections: [], empty: 'Connected - waiting for packets' }
  }

  const rel = snap.gpsTrail?.length
    ? snap.gpsTrail[snap.gpsTrail.length - 1]
    : null

  const sections = [
    {
      title: 'Link',
      fields: [
        { key: 'Seq', value: String(pkt.seq) },
        { key: 'Rate', value: `${st.rateHz.toFixed(1)} Hz` },
        { key: 'Age', value: st.ageS != null ? `${st.ageS.toFixed(2)} s` : '-' },
        { key: 'RX count', value: String(st.packetCount) },
        { key: 'Errors', value: String(st.errorCount) },
      ],
    },
    {
      title: 'Flight',
      fields: [
        { key: 'State', value: pkt.fcStateName, highlight: true },
        { key: 'Time', value: `${(pkt.timeMs / 1000).toFixed(3)} s` },
        { key: 'Baro alt', value: `${pkt.altitudeM.toFixed(1)} m` },
      ],
    },
    {
      title: 'GPS',
      fields: pkt.gpsFix
        ? [
            { key: 'Lat', value: pkt.lat.toFixed(7), highlight: true },
            { key: 'Lon', value: pkt.lon.toFixed(7), highlight: true },
            { key: 'Alt MSL', value: `${pkt.gpsAltM} m` },
            { key: 'Fix', value: GPS_FIX_NAMES[pkt.gpsFix] ?? String(pkt.gpsFix) },
            { key: 'Sats', value: String(pkt.gpsSats) },
            ...(rel
              ? [{
                  key: 'Rel E/N',
                  value: `E ${rel.eastM >= 0 ? '+' : ''}${rel.eastM.toFixed(1)} m | N ${rel.northM >= 0 ? '+' : ''}${rel.northM.toFixed(1)} m`,
                }]
              : []),
          ]
        : [
            { key: 'Fix', value: 'No fix', dim: true },
            { key: 'Sats', value: String(pkt.gpsSats) },
          ],
    },
    {
      title: 'Attitude',
      fields: [
        { key: 'Roll', value: `${fmtSign(pkt.rollDeg)}${pkt.rollDeg.toFixed(1)}°` },
        { key: 'Pitch', value: `${fmtSign(pkt.pitchDeg)}${pkt.pitchDeg.toFixed(1)}°` },
        { key: 'Yaw', value: `${fmtSign(pkt.yawDeg)}${pkt.yawDeg.toFixed(1)}°` },
        { key: 'Qw', value: fmtQuat(pkt.qW) },
        { key: 'Qx', value: fmtQuat(pkt.qX) },
        { key: 'Qy', value: fmtQuat(pkt.qY) },
        { key: 'Qz', value: fmtQuat(pkt.qZ) },
      ],
    },
    {
      title: 'IMU',
      fields: [
        { key: 'Accel X', value: `${fmtSign(pkt.accelG.x)}${pkt.accelG.x.toFixed(2)} g` },
        { key: 'Accel Y', value: `${fmtSign(pkt.accelG.y)}${pkt.accelG.y.toFixed(2)} g` },
        { key: 'Accel Z', value: `${fmtSign(pkt.accelG.z)}${pkt.accelG.z.toFixed(2)} g` },
        { key: 'Gyro X', value: `${fmtSign(pkt.gyroDps.x)}${pkt.gyroDps.x.toFixed(1)} °/s` },
        { key: 'Gyro Y', value: `${fmtSign(pkt.gyroDps.y)}${pkt.gyroDps.y.toFixed(1)} °/s` },
        { key: 'Gyro Z', value: `${fmtSign(pkt.gyroDps.z)}${pkt.gyroDps.z.toFixed(1)} °/s` },
      ],
    },
    {
      title: 'Flags',
      fields: [
        { key: 'PID', value: pkt.pidOn ? 'On' : 'Off', on: pkt.pidOn },
        { key: 'SD log', value: pkt.sdlogOn ? 'On' : 'Off', on: pkt.sdlogOn },
      ],
    },
  ]

  return { sections, empty: null }
})

function fmtSign(v) {
  return v >= 0 ? '+' : ''
}

function fmtQuat(v) {
  return `${v >= 0 ? '+' : ''}${v.toFixed(4)}`
}
</script>

<template>
  <div class="panel telemetry">
    <div class="panel-header">
      <span>Telemetry</span>
      <span class="status-pill" :class="linkClass">{{ linkLabel }}</span>
    </div>
    <div class="panel-body table-wrap">
      <p v-if="rows.empty" class="empty">{{ rows.empty }}</p>
      <table v-else class="telem-table">
        <template v-for="section in rows.sections" :key="section.title">
          <thead>
            <tr class="section-row">
              <th colspan="2">{{ section.title }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="field in section.fields" :key="field.key">
              <td class="key">{{ field.key }}</td>
              <td
                class="val"
                :class="{
                  accent: field.highlight,
                  dim: field.dim,
                  on: field.on,
                  off: field.on === false,
                }"
              >
                {{ field.value }}
              </td>
            </tr>
          </tbody>
        </template>
      </table>
    </div>
  </div>
</template>

<style scoped>
.telemetry {
  display: flex;
  flex-direction: column;
}

.table-wrap {
  flex: 1;
  min-height: 0;
  padding: 0;
  overflow-y: auto;
  overflow-x: hidden;
}

@media (min-width: 961px) {
  .telemetry {
    height: 100%;
    min-height: calc(var(--panel-header-h) + var(--panel-body-h));
  }

  .table-wrap {
    height: var(--panel-body-h);
    max-height: var(--panel-body-h);
  }
}

.empty {
  margin: 0;
  padding: 1.1rem 0.8rem;
  font-size: 0.85rem;
  color: var(--ink-faint);
}

.telem-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
}

.section-row th {
  text-align: left;
  padding: 0.4rem 0.8rem;
  background: var(--surface-2);
  color: var(--ink-faint);
  font-size: 0.72rem;
  font-weight: 500;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.section-row:first-child th {
  border-top: none;
}

tbody tr {
  border-bottom: 1px solid var(--line);
}

tbody tr:last-child {
  border-bottom: none;
}

.key {
  width: 38%;
  padding: 0.32rem 0.8rem;
  color: var(--ink-faint);
  font-size: 0.75rem;
  white-space: nowrap;
}

.val {
  padding: 0.32rem 0.8rem;
  color: var(--ink);
  text-align: right;
  font-family: var(--mono);
  font-size: 0.78rem;
  font-variant-numeric: tabular-nums;
}

.val.accent {
  color: var(--accent);
}

.val.dim {
  color: var(--ink-faint);
}

.val.on {
  color: var(--ok);
}

.val.off {
  color: var(--ink-faint);
}

@media (max-width: 960px) {
  .telemetry {
    height: auto;
    max-height: min(280px, 45vh);
  }

  .table-wrap {
    height: auto;
    max-height: none;
  }
}
</style>
