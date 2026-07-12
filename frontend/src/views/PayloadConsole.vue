<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AttitudeView3D from '../components/AttitudeView3D.vue'
import CollapsibleSection from '../components/CollapsibleSection.vue'
import GpsCoordinates from '../components/GpsCoordinates.vue'
import GpsMap from '../components/GpsMap.vue'
import GpsTrackChart from '../components/GpsTrackChart.vue'
import SerialConnectBar from '../components/SerialConnectBar.vue'
import TelemetryPanel from '../components/TelemetryPanel.vue'
import { subscribeTelemetry } from '../graphql/client.js'

const snapshot = ref(null)
let unsubscribe = null

const trail = computed(() => snapshot.value?.gpsTrail ?? [])
const packet = computed(() => snapshot.value?.packet ?? null)

const clock = ref('')
let clockTimer = null

onMounted(() => {
  unsubscribe = subscribeTelemetry(
    (data) => { snapshot.value = data },
    (err) => console.error('telemetry subscription:', err),
  )
  clockTimer = setInterval(() => {
    clock.value = new Date().toISOString().replace('T', ' ').slice(0, 19)
  }, 1000)
})

onUnmounted(() => {
  unsubscribe?.()
  clearInterval(clockTimer)
})
</script>

<template>
  <div class="console">
    <header class="top-bar">
      <div>
        <h1>Payload console</h1>
      </div>
      <div class="top-meta">
        <span class="clock">{{ clock }} UTC</span>
        <RouterLink to="/welcome" class="nav-link">Home</RouterLink>
      </div>
    </header>

    <CollapsibleSection :default-open="true">
      <SerialConnectBar />
    </CollapsibleSection>

    <section class="grid-main">
      <CollapsibleSection :default-open="true">
        <TelemetryPanel :snapshot="snapshot" />
      </CollapsibleSection>
      <CollapsibleSection :default-open="false">
        <AttitudeView3D :packet="packet" />
      </CollapsibleSection>
    </section>

    <section class="grid-gps">
      <CollapsibleSection :default-open="true">
        <GpsCoordinates :packet="packet" :trail="trail" />
      </CollapsibleSection>
      <CollapsibleSection :default-open="false">
        <GpsMap :trail="trail" :packet="packet" />
      </CollapsibleSection>
    </section>

    <CollapsibleSection :default-open="false">
      <GpsTrackChart :trail="trail" />
    </CollapsibleSection>
  </div>
</template>

<style scoped>
.console {
  width: 100%;
  max-width: 1240px;
  margin: 0 auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: end;
  gap: 1rem;
  padding: 0.25rem 0.1rem 0.85rem;
  border-bottom: 1px solid var(--line);
}

.subtitle {
  margin-top: 0.2rem;
  color: var(--ink-faint);
  font-size: 0.85rem;
}

.top-meta {
  display: flex;
  align-items: center;
  gap: 0.85rem;
}

.clock {
  font-family: var(--mono);
  font-size: 0.78rem;
  color: var(--ink-faint);
}

.nav-link {
  color: var(--ink);
  text-decoration: none;
  font-size: 0.85rem;
  border-bottom: 1px solid var(--line-strong);
  padding-bottom: 0.05rem;
}

.nav-link:hover {
  border-bottom-color: var(--ink);
}

.grid-main {
  display: grid;
  grid-template-columns: 1fr 1.15fr;
  gap: 0.75rem;
  align-items: start;
}

.grid-gps {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 0.75rem;
}

@media (min-width: 961px) {
  .grid-main :deep(.collapsible-section),
  .grid-gps :deep(.collapsible-section) {
    display: flex;
    flex-direction: column;
    min-height: 100%;
  }

  .grid-main :deep(.collapsible-section > .panel),
  .grid-gps :deep(.collapsible-section > .panel) {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: calc(var(--panel-header-h) + var(--panel-body-h));
  }
}

@media (max-width: 960px) {
  .console {
    padding: 0.7rem;
    gap: 0.55rem;
  }

  .top-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .top-meta {
    justify-content: space-between;
  }

  .grid-main,
  .grid-gps {
    grid-template-columns: 1fr;
    gap: 0.55rem;
  }
}
</style>
