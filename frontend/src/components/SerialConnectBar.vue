<script setup>
import { onMounted, ref } from 'vue'
import {
  CONNECT_SERIAL,
  DISCONNECT_SERIAL,
  LIST_PORTS,
  gqlRequest,
} from '../graphql/client.js'

const emit = defineEmits(['connected'])

const ports = ref([])
const selectedPort = ref('')
const baud = ref(115200)
const busy = ref(false)
const error = ref('')
const connected = ref(false)

async function refreshPorts() {
  try {
    const data = await gqlRequest(LIST_PORTS)
    ports.value = data.listSerialPorts
    if (!selectedPort.value && ports.value.length) {
      selectedPort.value = ports.value[0].device
    }
  } catch (e) {
    error.value = e.message
  }
}

async function connect() {
  if (!selectedPort.value) return
  busy.value = true
  error.value = ''
  try {
    await gqlRequest(CONNECT_SERIAL, { port: selectedPort.value, baud: baud.value })
    connected.value = true
    emit('connected')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

async function disconnect() {
  busy.value = true
  error.value = ''
  try {
    await gqlRequest(DISCONNECT_SERIAL)
    connected.value = false
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

onMounted(refreshPorts)
</script>

<template>
  <div class="panel serial-bar">
    <div class="panel-header">
      <span>Serial link</span>
      <span class="status-pill" :class="connected ? 'live' : 'offline'">
        {{ connected ? 'Connected' : 'Disconnected' }}
      </span>
    </div>
    <div class="panel-body controls">
      <div class="field">
        <div class="field-label">Port</div>
        <select v-model="selectedPort" class="field-input" :disabled="connected || busy">
          <option v-for="p in ports" :key="p.device" :value="p.device">
            {{ p.device }} - {{ p.description }}
          </option>
        </select>
      </div>
      <div class="field field-narrow">
        <div class="field-label">Baud</div>
        <input v-model.number="baud" class="field-input" type="number" :disabled="connected || busy" />
      </div>
      <button type="button" class="btn btn-primary" :disabled="busy || connected || !selectedPort" @click="connect">
        Connect
      </button>
      <button type="button" class="btn" :disabled="busy || !connected" @click="disconnect">
        Disconnect
      </button>
      <button type="button" class="btn" :disabled="busy" @click="refreshPorts">
        Refresh
      </button>
      <span v-if="error" class="error">{{ error }}</span>
    </div>
  </div>
</template>

<style scoped>
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  align-items: end;
}
.field {
  display: flex;
  flex-direction: column;
  min-width: 14rem;
}
.field-narrow {
  min-width: 6rem;
}
.field-input {
  width: 100%;
}
.error {
  font-size: 0.78rem;
  color: var(--accent);
  align-self: center;
}

@media (max-width: 960px) {
  .controls {
    flex-direction: column;
    align-items: stretch;
  }
  .field,
  .field-narrow {
    min-width: 0;
    width: 100%;
  }
  .btn {
    width: 100%;
  }
}
</style>
