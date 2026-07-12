import struct

LORA_TELEM_MAGIC0 = 0xFC
LORA_TELEM_MAGIC1 = 0x4C
LORA_TELEM_PACKET_SIZE = 49
PACKET_FMT = "<BBBBIhhhhhhhhhhhBBBiiiHH"
FC_TELEM_FLAG_PID_ON = 1 << 0
FC_TELEM_FLAG_SDLOG_ON = 1 << 1

QUAT_SCALE = 1.0 / 32767.0
CENTI_SCALE = 0.01
DECI_SCALE = 0.1

FC_STATE_NAMES = {
    0: "INIT",
    1: "PAD",
    2: "ASCENT",
    3: "APOGEE",
    4: "DESCENT",
    5: "RECOVERY",
}


def telem_crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def parse_packet(raw: bytes) -> dict:
    if len(raw) != LORA_TELEM_PACKET_SIZE:
        raise ValueError(f"expected {LORA_TELEM_PACKET_SIZE} bytes, got {len(raw)}")

    fields = struct.unpack(PACKET_FMT, raw)
    expected_crc = telem_crc16(raw[:-2])
    if expected_crc != fields[-1]:
        raise ValueError(f"CRC mismatch (got 0x{fields[-1]:04X}, expected 0x{expected_crc:04X})")

    (
        magic0,
        magic1,
        version,
        fc_state,
        time_ms,
        q_w,
        q_x,
        q_y,
        q_z,
        altitude_dm,
        accel_x_cg,
        accel_y_cg,
        accel_z_cg,
        gyro_x_cdps,
        gyro_y_cdps,
        gyro_z_cdps,
        flags,
        gps_fix,
        gps_sats,
        lat_e7,
        lon_e7,
        gps_alt_m,
        seq,
        _crc,
    ) = fields

    if magic0 != LORA_TELEM_MAGIC0 or magic1 != LORA_TELEM_MAGIC1:
        raise ValueError("bad magic bytes")
    if version != 1:
        raise ValueError(f"unsupported version {version}")

    return {
        "seq": seq,
        "fc_state": fc_state,
        "fc_state_name": FC_STATE_NAMES.get(fc_state, f"UNK({fc_state})"),
        "time_ms": time_ms,
        "q_w": q_w * QUAT_SCALE,
        "q_x": q_x * QUAT_SCALE,
        "q_y": q_y * QUAT_SCALE,
        "q_z": q_z * QUAT_SCALE,
        "altitude_m": altitude_dm * DECI_SCALE,
        "accel_g": (
            accel_x_cg * CENTI_SCALE,
            accel_y_cg * CENTI_SCALE,
            accel_z_cg * CENTI_SCALE,
        ),
        "gyro_dps": (
            gyro_x_cdps * CENTI_SCALE,
            gyro_y_cdps * CENTI_SCALE,
            gyro_z_cdps * CENTI_SCALE,
        ),
        "pid_on": bool(flags & FC_TELEM_FLAG_PID_ON),
        "sdlog_on": bool(flags & FC_TELEM_FLAG_SDLOG_ON),
        "gps_fix": gps_fix,
        "gps_sats": gps_sats,
        "lat": lat_e7 / 1.0e7,
        "lon": lon_e7 / 1.0e7,
        "gps_alt_m": gps_alt_m,
    }


def sync_packet(read_byte) -> bytes | None:
    """Sync one packet from a callable that reads one byte (or b'' on timeout)."""
    state = 0
    buf = bytearray()

    while True:
        chunk = read_byte()
        if not chunk:
            return None

        byte = chunk[0]

        if state == 0:
            if byte == LORA_TELEM_MAGIC0:
                buf = bytearray([byte])
                state = 1
            continue

        if state == 1:
            if byte != LORA_TELEM_MAGIC1:
                state = 0
                buf.clear()
                if byte == LORA_TELEM_MAGIC0:
                    buf.append(byte)
                    state = 1
                continue
            buf.append(byte)
            state = 2
            continue

        buf.append(byte)
        if len(buf) >= LORA_TELEM_PACKET_SIZE:
            pkt = bytes(buf[:LORA_TELEM_PACKET_SIZE])
            return pkt
