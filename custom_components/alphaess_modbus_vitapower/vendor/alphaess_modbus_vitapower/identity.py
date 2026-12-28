"""Serial numbers and firmware versions."""

from __future__ import annotations

from modbus_connection.model import integer, string

from .model import VitaPowerComponent

# Up to twelve battery modules, a 16-register ASCII serial each.
MODULE_SERIAL_ADDRESSES = tuple(0x02E0 + 0x10 * module for module in range(12))


class Identity(VitaPowerComponent):
    """What the battery says it is.

    The serial number sits at 0x0743, mirrored at 0x0706. 0x064A holds the
    inverter's own serial number.
    """

    firmware_inverter = string(0x0640, 5)
    firmware_slave = string(0x0645, 5)
    """Shown as the ARM firmware in the vendor's app."""
    inverter_serial = string(0x064A, 10)
    firmware_arm = string(0x0654, 5)
    serial_number = string(0x0743, 8)
    _ems_major = integer(0x074B, signed=False)
    _ems_minor = integer(0x074C, signed=False)
    _ems_patch = integer(0x074D, signed=False)
    _ems_suffix = string(0x074F, 4)
    wifi_serial = string(0x0753, 6)
    _module_serial_1 = string(MODULE_SERIAL_ADDRESSES[0], 16)
    _module_serial_2 = string(MODULE_SERIAL_ADDRESSES[1], 16)
    _module_serial_3 = string(MODULE_SERIAL_ADDRESSES[2], 16)
    _module_serial_4 = string(MODULE_SERIAL_ADDRESSES[3], 16)
    _module_serial_5 = string(MODULE_SERIAL_ADDRESSES[4], 16)
    _module_serial_6 = string(MODULE_SERIAL_ADDRESSES[5], 16)
    _module_serial_7 = string(MODULE_SERIAL_ADDRESSES[6], 16)
    _module_serial_8 = string(MODULE_SERIAL_ADDRESSES[7], 16)
    _module_serial_9 = string(MODULE_SERIAL_ADDRESSES[8], 16)
    _module_serial_10 = string(MODULE_SERIAL_ADDRESSES[9], 16)
    _module_serial_11 = string(MODULE_SERIAL_ADDRESSES[10], 16)
    _module_serial_12 = string(MODULE_SERIAL_ADDRESSES[11], 16)

    @property
    def ems_version(self) -> str | None:
        """The EMS firmware, such as ``1.1.24-CFU``."""
        parts = (self._ems_major, self._ems_minor, self._ems_patch)
        if any(part is None for part in parts):
            return None
        version = ".".join(str(part) for part in parts)
        if suffix := self._ems_suffix:
            return f"{version}-{suffix}"
        return version

    @property
    def module_serials(self) -> list[str]:
        """The serial number of each battery module, in module order."""
        serials = (getattr(self, f"_module_serial_{n}") for n in range(1, 13))
        return [serial for serial in serials if serial and serial.isprintable()]


# The module serial fields, for code that works on the register map.
MODULE_SERIAL_FIELDS = tuple(
    getattr(Identity, f"_module_serial_{n}") for n in range(1, 13)
)
