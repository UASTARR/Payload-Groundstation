from __future__ import annotations

import asyncio
from typing import AsyncGenerator, Optional

import strawberry
from serial.tools import list_ports

from attitude_math import euler_degrees
from link_state import LinkState, latlon_to_local_m
from serial_service import SerialService

GPS_FIX_NAMES = {0: "none", 1: "2D", 2: "3D", 3: "3D+DGPS"}


@strawberry.type
class Vector3:
    x: float
    y: float
    z: float


@strawberry.type
class TelemetryPacket:
    seq: int
    fc_state: int
    fc_state_name: str
    time_ms: int
    q_w: float
    q_x: float
    q_y: float
    q_z: float
    altitude_m: float
    accel_g: Vector3
    gyro_dps: Vector3
    pid_on: bool
    sdlog_on: bool
    gps_fix: int
    gps_fix_name: str
    gps_sats: int
    lat: float
    lon: float
    gps_alt_m: int
    roll_deg: float
    pitch_deg: float
    yaw_deg: float


@strawberry.type
class GpsPoint:
    lat: float
    lon: float
    alt_m: int
    east_m: float
    north_m: float


@strawberry.type
class LinkStatus:
    connected: bool
    has_packet: bool
    stale: bool
    age_s: Optional[float]
    packet_count: int
    error_count: int
    rate_hz: float
    port: Optional[str]
    baud: Optional[int]


@strawberry.type
class TelemetrySnapshot:
    status: LinkStatus
    packet: Optional[TelemetryPacket]
    gps_trail: list[GpsPoint]
    gps_origin_lat: Optional[float]
    gps_origin_lon: Optional[float]


@strawberry.type
class SerialPortInfo:
    device: str
    description: str


def _packet_from_dict(pkt: dict) -> TelemetryPacket:
    roll, pitch, yaw = euler_degrees(pkt["q_w"], pkt["q_x"], pkt["q_y"], pkt["q_z"])
    ax, ay, az = pkt["accel_g"]
    gx, gy, gz = pkt["gyro_dps"]
    return TelemetryPacket(
        seq=pkt["seq"],
        fc_state=pkt["fc_state"],
        fc_state_name=pkt["fc_state_name"],
        time_ms=pkt["time_ms"],
        q_w=pkt["q_w"],
        q_x=pkt["q_x"],
        q_y=pkt["q_y"],
        q_z=pkt["q_z"],
        altitude_m=pkt["altitude_m"],
        accel_g=Vector3(x=ax, y=ay, z=az),
        gyro_dps=Vector3(x=gx, y=gy, z=gz),
        pid_on=pkt["pid_on"],
        sdlog_on=pkt["sdlog_on"],
        gps_fix=pkt["gps_fix"],
        gps_fix_name=GPS_FIX_NAMES.get(pkt["gps_fix"], str(pkt["gps_fix"])),
        gps_sats=pkt["gps_sats"],
        lat=pkt["lat"],
        lon=pkt["lon"],
        gps_alt_m=pkt["gps_alt_m"],
        roll_deg=roll,
        pitch_deg=pitch,
        yaw_deg=yaw,
    )


def build_snapshot(state: LinkState) -> TelemetrySnapshot:
    snap = state.snapshot()
    age = snap["age_s"]
    stale = age is not None and age > 2.0
    status = LinkStatus(
        connected=snap["connected"],
        has_packet=snap["packet"] is not None,
        stale=stale,
        age_s=age,
        packet_count=snap["packet_count"],
        error_count=snap["error_count"],
        rate_hz=snap["rate_hz"],
        port=snap["port"],
        baud=snap["baud"],
    )

    packet = _packet_from_dict(snap["packet"]) if snap["packet"] else None
    origin = snap["gps_origin"]
    trail: list[GpsPoint] = []
    if origin is not None:
        olat, olon = origin
        for lat, lon, alt in snap["gps_trail"]:
            east, north = latlon_to_local_m(lat, lon, olat, olon)
            trail.append(GpsPoint(lat=lat, lon=lon, alt_m=alt, east_m=east, north_m=north))

    return TelemetrySnapshot(
        status=status,
        packet=packet,
        gps_trail=trail,
        gps_origin_lat=origin[0] if origin else None,
        gps_origin_lon=origin[1] if origin else None,
    )


link_state = LinkState()
serial_service = SerialService(link_state)


@strawberry.type
class Query:
    @strawberry.field
    def link_status(self) -> LinkStatus:
        return build_snapshot(link_state).status

    @strawberry.field
    def telemetry_snapshot(self) -> TelemetrySnapshot:
        return build_snapshot(link_state)

    @strawberry.field
    def list_serial_ports(self) -> list[SerialPortInfo]:
        ports = []
        for p in list_ports.comports():
            ports.append(SerialPortInfo(device=p.device, description=p.description or p.device))
        return ports


@strawberry.type
class Mutation:
    @strawberry.mutation
    def connect_serial(self, port: str, baud: int = 115200) -> LinkStatus:
        serial_service.connect(port, baud)
        return build_snapshot(link_state).status

    @strawberry.mutation
    def disconnect_serial(self) -> LinkStatus:
        serial_service.disconnect()
        return build_snapshot(link_state).status


@strawberry.type
class Subscription:
    @strawberry.subscription
    async def telemetry_snapshot(self) -> AsyncGenerator[TelemetrySnapshot, None]:
        while True:
            yield build_snapshot(link_state)
            await asyncio.sleep(0.05)


schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)
