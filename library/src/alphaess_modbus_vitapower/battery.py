"""The battery, the 0x0100 register block."""

from __future__ import annotations

from modbus_connection.model import gauge, integer, uint32

from .codes import (
    BATTERY_FAULTS,
    BATTERY_WARNINGS,
    CHARGE_STATES,
    DISCHARGE_STATES,
    RELAY_STATES,
    active_codes,
    format_version,
)
from .model import VitaPowerComponent


class Battery(VitaPowerComponent):
    """State of charge, cells, BMS limits and the battery's energy counters.

    One block from 0x0100 to 0x012F, read in a single request. Current and
    power are positive while discharging and negative while charging.
    """

    voltage = gauge(0x0100, 0.1, signed=False, unit="V")
    current = gauge(0x0101, 0.1, signed=True, unit="A")
    """Negative while charging."""
    soc = gauge(0x0102, 0.1, signed=False, unit="%")
    status = integer(0x0103, signed=False)
    """High byte charge state, low byte discharge state; see ``charge_state``."""
    relay_status = integer(0x0104, signed=False)
    """Which relays are closed; see ``relay_state``."""

    min_cell_voltage_pack = integer(0x0105, signed=False)
    min_cell_voltage_cell = integer(0x0106, signed=False)
    min_cell_voltage = gauge(0x0107, 0.001, signed=False, unit="V")
    max_cell_voltage_pack = integer(0x0108, signed=False)
    max_cell_voltage_cell = integer(0x0109, signed=False)
    max_cell_voltage = gauge(0x010A, 0.001, signed=False, unit="V")
    min_cell_temperature_pack = integer(0x010B, signed=False)
    min_cell_temperature_cell = integer(0x010C, signed=False)
    min_cell_temperature = gauge(0x010D, 0.1, signed=True, unit="°C")
    max_cell_temperature_pack = integer(0x010E, signed=False)
    max_cell_temperature_cell = integer(0x010F, signed=False)
    max_cell_temperature = gauge(0x0110, 0.1, signed=True, unit="°C")

    max_charge_current = gauge(0x0111, 0.1, signed=False, unit="A")
    """Set by the BMS, and raised while charging (61.9 A idle, 156.9 A charging)."""
    max_discharge_current = gauge(0x0112, 0.1, signed=False, unit="A")
    max_charge_voltage = gauge(0x0113, 0.1, signed=False, unit="V")
    min_discharge_voltage = gauge(0x0114, 0.1, signed=False, unit="V")
    bms_version = integer(0x0115, signed=False)
    """The BMU software: 102 is V1.02; see ``bms_firmware``."""
    lmu_version = integer(0x0116, signed=False)
    iso_version = integer(0x0117, signed=False)
    module_count = integer(0x0118, signed=False)
    capacity = gauge(0x0119, 0.1, signed=False, unit="kWh")
    soh = gauge(0x011B, 0.1, signed=False, unit="%")
    warning = uint32(0x011C)
    """Warning bitmask, 0 is no warning; see ``active_warnings``."""
    fault = uint32(0x011E)
    """Fault bitmask, 0 is no fault; see ``active_faults``."""

    energy_charged = uint32(0x0120, scale=0.1, unit="kWh")
    """Updated in batches by the battery, minutes behind, not live."""
    energy_discharged = uint32(0x0122, scale=0.1, unit="kWh")
    energy_charged_from_grid = uint32(0x0124, scale=0.1, unit="kWh")
    dc_power = integer(0x0126, signed=True, unit="W")
    """Battery-side power; negative while charging."""

    max_charge_power = integer(0x012C, signed=False, unit="W")
    """The BMS charge limit: battery voltage times ``max_charge_current``."""
    max_discharge_power = integer(0x012D, signed=False, unit="W")
    """The BMS discharge limit: battery voltage times ``max_discharge_current``."""
    soc_calibration = integer(0x012F, signed=False)
    """The BMS's state-of-charge calibration status; 0 in every scan so far.

    Read only. 0x012E between it and the limits is never written.
    """

    @property
    def active_warnings(self) -> list[str] | None:
        """The names of the warnings set in ``warning``."""
        return (
            None
            if self.warning is None
            else active_codes(self.warning, BATTERY_WARNINGS)
        )

    @property
    def active_faults(self) -> list[str] | None:
        """The names of the faults set in ``fault``."""
        return None if self.fault is None else active_codes(self.fault, BATTERY_FAULTS)

    @property
    def charge_state(self) -> str | None:
        """Whether the BMS lets the battery charge: disabled, enabled or forced."""
        if self.status is None:
            return None
        return CHARGE_STATES.get(self.status >> 8)

    @property
    def discharge_state(self) -> str | None:
        """Whether the BMS lets the battery discharge: disabled or enabled."""
        if self.status is None:
            return None
        return DISCHARGE_STATES.get(self.status & 0xFF)

    @property
    def relay_state(self) -> str | None:
        """Which relays are closed: open, discharge_closed, charge_closed, closed."""
        if self.relay_status is None:
            return None
        return RELAY_STATES.get(self.relay_status)

    @property
    def bms_firmware(self) -> str | None:
        """The BMU software as a version, such as ``V1.02``."""
        return format_version(self.bms_version)
