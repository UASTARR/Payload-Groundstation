import math

YAW_VIS_INVERT = True

NED_TO_PLOT = (
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, -1.0),
)


def fusion_quaternion_to_euler_rad(w: float, x: float, y: float, z: float) -> tuple[float, float, float]:
    roll = math.atan2(y * z + w * x, w * w + z * z - 0.5)
    pitch = math.asin(max(-1.0, min(1.0, 2.0 * (w * y - x * z))))
    yaw = math.atan2(x * y + w * z, w * w + x * x - 0.5)
    return roll, pitch, yaw


def fusion_quaternion_to_matrix(w: float, x: float, y: float, z: float) -> tuple[tuple[float, float, float], ...]:
    two_w = 2.0 * w
    two_x = 2.0 * x
    two_y = 2.0 * y
    two_z = 2.0 * z
    return (
        (two_w * w - 1.0 + two_x * x, two_x * y - two_w * z, two_x * z + two_w * y),
        (two_x * y + two_w * z, two_w * w - 1.0 + two_y * y, two_y * z - two_w * x),
        (two_x * z - two_w * y, two_y * z + two_w * x, two_w * w - 1.0 + two_z * z),
    )


def euler_zyx_to_matrix(roll: float, pitch: float, yaw: float) -> tuple[tuple[float, float, float], ...]:
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return (
        (cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr),
        (sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr),
        (-sp, cp * sr, cp * cr),
    )


def _mat_mul3(
    a: tuple[tuple[float, float, float], ...],
    b: tuple[tuple[float, float, float], ...],
) -> tuple[tuple[float, float, float], ...]:
    out = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    for i in range(3):
        for j in range(3):
            out[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
    return tuple(tuple(row) for row in out)


def rotation_body_to_plot(w: float, x: float, y: float, z: float) -> tuple[tuple[float, float, float], ...]:
    if YAW_VIS_INVERT:
        roll, pitch, yaw = fusion_quaternion_to_euler_rad(w, x, y, z)
        yaw = -yaw
        r_ned = euler_zyx_to_matrix(roll, pitch, yaw)
    else:
        r_ned = fusion_quaternion_to_matrix(w, x, y, z)
    return _mat_mul3(NED_TO_PLOT, r_ned)


def body_vector_in_plot(
    r_plot: tuple[tuple[float, float, float], ...],
    v: tuple[float, float, float],
    scale: float,
) -> tuple[float, float, float]:
    return (
        scale * (r_plot[0][0] * v[0] + r_plot[0][1] * v[1] + r_plot[0][2] * v[2]),
        scale * (r_plot[1][0] * v[0] + r_plot[1][1] * v[1] + r_plot[1][2] * v[2]),
        scale * (r_plot[2][0] * v[0] + r_plot[2][1] * v[1] + r_plot[2][2] * v[2]),
    )


def euler_degrees(w: float, x: float, y: float, z: float) -> tuple[float, float, float]:
    roll, pitch, yaw = fusion_quaternion_to_euler_rad(w, x, y, z)
    if YAW_VIS_INVERT:
        yaw = -yaw
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)
