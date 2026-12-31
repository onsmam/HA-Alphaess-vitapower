"""Diagnostics support for AlphaESS VitaPower."""

from typing import Any

from modbus_connection import ModbusError

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .coordinator import VitaPowerConfigEntry

TO_REDACT = {
    CONF_HOST,
    "serial_number",
    "inverter_serial",
    "module_serials",
    "wifi_serial",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: VitaPowerConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    device = entry.runtime_data.readings.device
    raw = read_error = None
    try:
        raw = await device.async_read_raw(redact_serial=True)
    except ModbusError as err:
        read_error = type(err).__name__

    battery = device.battery
    inverter = device.inverter
    identity = device.identity
    return async_redact_data(
        {
            "entry": dict(entry.data),
            "serial_number": device.serial_number,
            "inverter_serial": identity.inverter_serial,
            "module_serials": identity.module_serials,
            "wifi_serial": identity.wifi_serial,
            "firmware": {
                "ems": identity.ems_version,
                "inverter": identity.firmware_inverter,
                "slave": identity.firmware_slave,
                "arm": identity.firmware_arm,
                "bms": battery.bms_firmware,
                "lmu": battery.lmu_version,
                "iso": battery.iso_version,
            },
            "readings_failed": sorted(entry.runtime_data.readings.data.failed),
            "live_failed": sorted(entry.runtime_data.live.data.failed),
            "settings_failed": sorted(entry.runtime_data.settings.data.failed),
            "status": {
                "work_mode": inverter.work_mode_name,
                "charge_state": battery.charge_state,
                "discharge_state": battery.discharge_state,
                "relay_state": battery.relay_state,
                "soc_calibration": battery.soc_calibration,
            },
            "fault_codes": {
                "battery_warning": battery.active_warnings,
                "battery_fault": battery.active_faults,
                "inverter_warning": inverter.active_warnings,
                "inverter_fault": inverter.active_faults,
                "system_fault": device.system.active_faults,
            },
            "cells": {
                "min_voltage": [
                    battery.min_cell_voltage_pack,
                    battery.min_cell_voltage_cell,
                ],
                "max_voltage": [
                    battery.max_cell_voltage_pack,
                    battery.max_cell_voltage_cell,
                ],
                "min_temperature": [
                    battery.min_cell_temperature_pack,
                    battery.min_cell_temperature_cell,
                ],
                "max_temperature": [
                    battery.max_cell_temperature_pack,
                    battery.max_cell_temperature_cell,
                ],
            },
            "read_error": read_error,
            "raw": raw,
        },
        TO_REDACT,
    )
