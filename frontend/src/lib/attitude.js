/** Attitude math for Fusion NED quaternion -> Z-up plot frame. */

const YAW_VIS_INVERT = true

const NED_TO_PLOT = [
  [1, 0, 0],
  [0, 1, 0],
  [0, 0, -1],
]

export function fusionQuaternionToEulerRad(w, x, y, z) {
  const roll = Math.atan2(y * z + w * x, w * w + z * z - 0.5)
  const pitch = Math.asin(Math.max(-1, Math.min(1, 2 * (w * y - x * z))))
  const yaw = Math.atan2(x * y + w * z, w * w + x * x - 0.5)
  return { roll, pitch, yaw }
}

/** Body -> NED rotation matrix (FusionQuaternionToMatrix). */
export function fusionQuaternionToMatrix(w, x, y, z) {
  const twoW = 2 * w
  const twoX = 2 * x
  const twoY = 2 * y
  const twoZ = 2 * z
  return [
    [twoW * w - 1 + twoX * x, twoX * y - twoW * z, twoX * z + twoW * y],
    [twoX * y + twoW * z, twoW * w - 1 + twoY * y, twoY * z - twoW * x],
    [twoX * z - twoW * y, twoY * z + twoW * x, twoW * w - 1 + twoZ * z],
  ]
}

function eulerZyxToMatrix(roll, pitch, yaw) {
  const cr = Math.cos(roll), sr = Math.sin(roll)
  const cp = Math.cos(pitch), sp = Math.sin(pitch)
  const cy = Math.cos(yaw), sy = Math.sin(yaw)
  return [
    [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
    [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
    [-sp, cp * sr, cp * cr],
  ]
}

function matMul3(a, b) {
  const out = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      out[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
    }
  }
  return out
}

export function eulerDegrees(w, x, y, z) {
  let { roll, pitch, yaw } = fusionQuaternionToEulerRad(w, x, y, z)
  if (YAW_VIS_INVERT) yaw = -yaw
  return {
    roll: (roll * 180) / Math.PI,
    pitch: (pitch * 180) / Math.PI,
    yaw: (yaw * 180) / Math.PI,
  }
}

/** Maps body-frame vectors to the Z-up plot frame. */
export function rotationBodyToPlot(w, x, y, z) {
  let rNed
  if (YAW_VIS_INVERT) {
    let { roll, pitch, yaw } = fusionQuaternionToEulerRad(w, x, y, z)
    yaw = -yaw
    rNed = eulerZyxToMatrix(roll, pitch, yaw)
  } else {
    rNed = fusionQuaternionToMatrix(w, x, y, z)
  }
  return matMul3(NED_TO_PLOT, rNed)
}

export function bodyVectorInPlot(R, v, scale) {
  return [
    scale * (R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2]),
    scale * (R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2]),
    scale * (R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2]),
  ]
}
