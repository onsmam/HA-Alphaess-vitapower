"""The few readings worth following faster than a full poll."""

from __future__ import annotations

from modbus_connection.model import gauge, int32, integer

from .model import VitaPowerComponent


class Live(VitaPowerComponent):
    """Power on both sides of the inverter, and the battery's voltage and current.

    The same registers ``Battery`` and ``Inverter`` read, in two small requests
    instead of a full poll's five. Everything is positive while discharging and
    negative while charging.
    """

    voltage = gauge(0x0100, 0.1, signed=False, unit="V")
    current = gauge(0x0101, 0.1, signed=True, unit="A")
    dc_power = integer(0x0126, signed=True, unit="W")
    """Battery-side power."""
    ac_power = int32(0x040C, unit="W")
