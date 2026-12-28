"""The inverter, the 0x0400 register block, and the system fault register."""

from __future__ import annotations

from modbus_connection.model import gauge, int32, integer, uint32

from .codes import (
    INVERTER_EXTENDED_FAULTS_1,
    INVERTER_EXTENDED_FAULTS_2,
    INVERTER_FAULTS_1,
    INVERTER_FAULTS_2,
    INVERTER_WARNINGS_1,
    INVERTER_WARNINGS_2,
    SYSTEM_FAULTS,
    WORK_MODES,
    active_codes,
    combined_codes,
)
from .model import VitaPowerComponent


class Inverter(VitaPowerComponent):
    """AC and backup output, frequency, temperature, warnings and faults.

    The VitaPower is single phase: the L2 and L3 registers read 0 and are left
    out. ``ac_power`` is positive while discharging, negative while charging.
    """

    grid_voltage = gauge(0x0400, 0.1, signed=False, unit="V")
    ac_current = gauge(0x0403, 0.1, signed=False, unit="A")
    """Always positive, whichever way the power flows."""
    ac_power = int32(0x040C, unit="W")
    backup_voltage = gauge(0x040E, 0.1, signed=False, unit="V")
    """The backup (EPS) output; it follows the grid while the grid is up."""
    backup_current = gauge(0x0411, 0.1, signed=True, unit="A")
    backup_power = uint32(0x041A, unit="W")
    grid_frequency = gauge(0x041C, 0.01, signed=False, unit="Hz")
    temperature = gauge(0x0435, 0.1, signed=True, unit="°C")
    warning_1 = uint32(0x0436)
    warning_2 = uint32(0x0438)
    fault = uint32(0x043A)
    """Fault bitmask 1, 0 is no fault; see ``active_faults``."""
    fault_2 = uint32(0x043C)
    work_mode = integer(0x0440, signed=False)
    """1 while running normally; see ``work_mode_name``."""
    reactive_power = integer(0x0445, signed=True, unit="var")
    """Signed in the low word only: 0x0444 stays 0, also when negative."""
    apparent_power = int32(0x0446, unit="VA")
    fault_extended_1 = uint32(0x044B)
    fault_extended_2 = uint32(0x044D)

    @property
    def active_warnings(self) -> list[str] | None:
        """The names of the warnings set in both warning bitmasks."""
        return combined_codes(
            (
                (self.warning_1, INVERTER_WARNINGS_1),
                (self.warning_2, INVERTER_WARNINGS_2),
            )
        )

    @property
    def active_faults(self) -> list[str] | None:
        """The names of the faults set in all four fault bitmasks."""
        return combined_codes(
            (
                (self.fault, INVERTER_FAULTS_1),
                (self.fault_2, INVERTER_FAULTS_2),
                (self.fault_extended_1, INVERTER_EXTENDED_FAULTS_1),
                (self.fault_extended_2, INVERTER_EXTENDED_FAULTS_2),
            )
        )

    @property
    def work_mode_name(self) -> str | None:
        """What the inverter is doing: online, wait, fault, update_arm, ..."""
        if self.work_mode is None:
            return None
        return WORK_MODES.get(self.work_mode)


class System(VitaPowerComponent):
    """The system fault register."""

    fault = uint32(0x08D4)
    """Fault bitmask, 0 is no fault; see ``active_faults``."""

    @property
    def active_faults(self) -> list[str] | None:
        """The names of the faults set in ``fault``."""
        return None if self.fault is None else active_codes(self.fault, SYSTEM_FAULTS)
