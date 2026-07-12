const base = import.meta.env.BASE_URL || '/'
const gqlPath = `${base}graphql`.replace(/\/+/g, '/')
const GRAPHQL_HTTP = import.meta.env.VITE_GRAPHQL_HTTP || gqlPath
const wsProto = location.protocol === 'https:' ? 'wss' : 'ws'
const GRAPHQL_WS = import.meta.env.VITE_GRAPHQL_WS || `${wsProto}://${location.host}${gqlPath}`

export async function gqlRequest(query, variables = {}) {
  const res = await fetch(GRAPHQL_HTTP, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }),
  })
  const json = await res.json()
  if (json.errors?.length) {
    throw new Error(json.errors.map((e) => e.message).join('; '))
  }
  return json.data
}

export function subscribeTelemetry(onData, onError) {
  let ws
  let closed = false

  const connect = () => {
    if (closed) return
    ws = new WebSocket(GRAPHQL_WS, 'graphql-transport-ws')

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: 'connection_init' }))
      ws.send(JSON.stringify({
        id: '1',
        type: 'subscribe',
        payload: {
          query: `subscription {
            telemetrySnapshot {
              status { connected hasPacket stale ageS packetCount errorCount rateHz port baud }
              gpsOriginLat gpsOriginLon
              gpsTrail { lat lon altM eastM northM }
              packet {
                seq fcState fcStateName timeMs altitudeM
                qW qX qY qZ rollDeg pitchDeg yawDeg
                accelG { x y z } gyroDps { x y z }
                pidOn sdlogOn gpsFix gpsFixName gpsSats lat lon gpsAltM
              }
            }
          }`,
        },
      }))
    }

    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data)
      if (msg.type === 'next' && msg.payload?.data?.telemetrySnapshot) {
        onData(msg.payload.data.telemetrySnapshot)
      }
      if (msg.type === 'error' && onError) {
        onError(new Error(JSON.stringify(msg.payload)))
      }
    }

    ws.onerror = () => {
      if (onError) onError(new Error('WebSocket error'))
    }

    ws.onclose = () => {
      if (!closed) setTimeout(connect, 2000)
    }
  }

  connect()

  return () => {
    closed = true
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ id: '1', type: 'complete' }))
      ws.close()
    }
  }
}

export const LIST_PORTS = `
  query { listSerialPorts { device description } }
`

export const CONNECT_SERIAL = `
  mutation($port: String!, $baud: Int!) {
    connectSerial(port: $port, baud: $baud) { connected port baud }
  }
`

export const DISCONNECT_SERIAL = `
  mutation { disconnectSerial { connected } }
`
