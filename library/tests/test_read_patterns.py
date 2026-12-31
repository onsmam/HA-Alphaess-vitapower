"""How many requests a poll costs, and which registers it never touches."""

from __future__ import annotations

from modbus_connection.mock import MockModbusUnit, ReadEvent

from alphaess_modbus_vitapower import VitaPower


def reads(unit: MockModbusUnit) -> list[tuple[int, int]]:
    """The reads since the last call, as (address, count)."""
    taken = [(event.address, event.count) for event in unit.read_events]
    unit.read_events.clear()
    return taken


async def test_first_readings_poll_reads_identity_once(
    unit: MockModbusUnit, vitapower: VitaPower
) -> None:
    await vitapower.async_update_readings()

    assert reads(unit) == [
        (0x02E0, 96),  # battery module serials 1-6
        (0x0340, 96),  # battery module serials 7-12
        (0x0640, 25),  # firmware and inverter serial
        (0x0743, 22),  # serial number, EMS version, Wi-Fi serial
        (0x0100, 48),  # battery
        (0x0400, 72),  # inverter
        (0x044B, 4),  # inverter extended faults
        (0x0880, 9),  # dispatch
        (0x08D4, 2),  # system fault
    ]

    await vitapower.async_update_readings()
    assert reads(unit) == [
        (0x0100, 48),
        (0x0400, 72),
        (0x044B, 4),
        (0x0880, 9),
        (0x08D4, 2),
    ]


async def test_live_poll(unit: MockModbusUnit, vitapower: VitaPower) -> None:
    await vitapower.async_update_readings()
    reads(unit)

    await vitapower.async_update_live()

    assert reads(unit) == [(0x0100, 39), (0x040C, 2)]
    live, battery = vitapower.live, vitapower.battery
    assert (live.voltage, live.current) == (battery.voltage, battery.current)
    assert live.dc_power == battery.dc_power == 857
    assert live.ac_power == vitapower.inverter.ac_power == 797


async def test_settings_poll(unit: MockModbusUnit, vitapower: VitaPower) -> None:
    await vitapower.async_update_readings()
    reads(unit)

    await vitapower.async_update_settings()

    assert reads(unit) == [(0x0800, 1), (0x0850, 6)]


async def test_never_reads_unstable_or_network_registers(
    unit: MockModbusUnit, vitapower: VitaPower
) -> None:
    await vitapower.async_update()
    await vitapower.async_read_raw()

    touched = {
        address
        for event in unit.read_events
        if isinstance(event, ReadEvent)
        for address in range(event.address, event.address + event.count)
    }
    assert not touched & {0x0448, 0x0449}  # meaning shifts
    assert not touched & set(range(0x0808, 0x0811))  # network settings
    assert not touched & {0x0453, 0x0454, *range(0x072C, 0x0740)}  # refused
