"""Support for AlphaESS VitaPower binary sensors."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, override

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import VitaPowerConfigEntry
from .entity import VitaPowerEntity, VitaPowerEntityDescription
from .vendor.alphaess_modbus_vitapower import VitaPower

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class VitaPowerBinarySensorDescription(
    VitaPowerEntityDescription, BinarySensorEntityDescription
):
    """Describe a VitaPower binary sensor."""

    value_fn: Callable[[VitaPower], bool | int | None]
    """A flag, or a bitmask that is on while any bit is set."""
    codes_fn: Callable[[VitaPower], list[str] | None] | None = None
    """The names of the bits set, shown as the ``codes`` attribute."""


def _problem(
    key: str, component: str, codes_fn: Callable[[VitaPower], list[str] | None]
) -> VitaPowerBinarySensorDescription:
    """On while any warning or fault bit is set; their names as ``codes``."""
    return VitaPowerBinarySensorDescription(
        key=key,
        translation_key=key,
        component=component,
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda device: (
            None if (codes := codes_fn(device)) is None else bool(codes)
        ),
        codes_fn=codes_fn,
    )


BINARY_SENSOR_DESCRIPTIONS: tuple[VitaPowerBinarySensorDescription, ...] = (
    VitaPowerBinarySensorDescription(
        key="dispatch_active",
        translation_key="dispatch_active",
        component="dispatch",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda device: device.dispatch.active,
    ),
    _problem(
        "battery_warning", "battery", lambda device: device.battery.active_warnings
    ),
    _problem("battery_fault", "battery", lambda device: device.battery.active_faults),
    _problem(
        "inverter_warning", "inverter", lambda device: device.inverter.active_warnings
    ),
    _problem(
        "inverter_fault", "inverter", lambda device: device.inverter.active_faults
    ),
    _problem("system_fault", "system", lambda device: device.system.active_faults),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VitaPowerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the VitaPower binary sensor platform."""
    async_add_entities(
        VitaPowerBinarySensor(entry.runtime_data, description)
        for description in BINARY_SENSOR_DESCRIPTIONS
    )


class VitaPowerBinarySensor(VitaPowerEntity, BinarySensorEntity):
    """Defines a VitaPower binary sensor."""

    entity_description: VitaPowerBinarySensorDescription

    @property
    @override
    def is_on(self) -> bool | None:
        value = self.entity_description.value_fn(self.coordinator.device)
        return None if value is None else bool(value)

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if (codes_fn := self.entity_description.codes_fn) is None:
            return None
        return {"codes": codes_fn(self.coordinator.device) or []}
