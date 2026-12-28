"""Status registers and fault bitmasks, decoded."""

from __future__ import annotations

from modbus_connection.mock import MockModbusUnit

from alphaess_modbus_vitapower import VitaPower, active_codes, format_version
from alphaess_modbus_vitapower.codes import BATTERY_FAULTS, SYSTEM_FAULTS


def test_active_codes() -> None:
    assert active_codes(0, SYSTEM_FAULTS) == []
    assert active_codes(None, SYSTEM_FAULTS) == []
    assert active_codes(0b1000001, SYSTEM_FAULTS) == ["network_card_fault", "bms_lost"]
    # A bit the table leaves out keeps its number.
    assert active_codes(1 << 20, BATTERY_FAULTS) == ["bit_20"]


def test_format_version() -> None:
    assert format_version(102) == "V1.02"
    assert format_version(100) == "V1.00"
    assert format_version(0) is None
    assert format_version(None) is None


async def test_decoded_from_the_registers(
    unit: MockModbusUnit, vitapower: VitaPower
) -> None:
    unit.holding.update(
        {
            0x0103: 0x0201,  # forced charging, discharge enabled
            0x0104: 2,  # only the charge relay closed
            0x011C: 0,
            0x011D: 1 << 6,  # cell over voltage
            0x011E: 0,
            0x011F: 1 << 2,  # circuit breaker open
            0x0436: 0,
            0x0437: 1 << 11,  # grid loss
            0x0439: 1,  # inverter voltage low
            0x043B: 1,  # grid over-voltage
            0x043D: 1 << 3,  # inverter over-temperature
            0x044C: 1 << 7,  # utility loss
            0x044E: 1 << 7,  # watchdog
            0x0440: 4,  # fault mode
            0x08D5: 1 << 6,  # BMS lost
        }
    )

    await vitapower.async_update()

    battery = vitapower.battery
    assert battery.charge_state == "forced"
    assert battery.discharge_state == "enabled"
    assert battery.relay_state == "charge_closed"
    assert battery.active_warnings == ["cell_over_voltage"]
    assert battery.active_faults == ["circuit_breaker_open"]
    inverter = vitapower.inverter
    assert inverter.work_mode_name == "fault"
    assert inverter.active_warnings == ["grid_loss", "inv_volt_low"]
    assert inverter.active_faults == [
        "grid_ovp",
        "inv_otp",
        "utility_loss",
        "watchdog",
    ]
    assert vitapower.system.active_faults == ["bms_lost"]


async def test_nothing_set_in_a_scan(vitapower: VitaPower) -> None:
    await vitapower.async_update()

    assert vitapower.battery.active_faults == []
    assert vitapower.inverter.active_faults == []
    assert vitapower.inverter.active_warnings == []
    assert vitapower.inverter.work_mode_name == "online"
    assert vitapower.battery.bms_firmware == "V1.02"
    # Discharging 797 W with 15 var of reactive power drawn.
    assert vitapower.inverter.apparent_power == 797
    assert vitapower.inverter.reactive_power == -15
