"""Support for the AlphaESS VitaPower calibration charge."""

from dataclasses import dataclass
from typing import Any, override

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .coordinator import VitaPowerConfigEntry, VitaPowerRuntimeData
from .entity import VitaPowerEntity, VitaPowerEntityDescription

PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class VitaPowerSwitchDescription(VitaPowerEntityDescription, SwitchEntityDescription):
    """Describe a VitaPower switch."""


CALIBRATION_DESCRIPTION = VitaPowerSwitchDescription(
    key="calibration",
    translation_key="calibration",
    component="dispatch",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VitaPowerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the VitaPower switch platform."""
    async_add_entities(
        [VitaPowerCalibrationSwitch(entry.runtime_data, CALIBRATION_DESCRIPTION)]
    )


class VitaPowerCalibrationSwitch(VitaPowerEntity, SwitchEntity, RestoreEntity):
    """Charge past "100 %" until the BMS reports the battery full.

    It balances the cells and lets the battery recalibrate its state of
    charge; the switch turns itself off once the charge is done.
    """

    entity_description: VitaPowerSwitchDescription

    def __init__(
        self,
        runtime_data: VitaPowerRuntimeData,
        entity_description: VitaPowerSwitchDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(runtime_data, entity_description)
        self._controller = runtime_data.controller

    @override
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) is not None and (
            last.state == STATE_ON
        ):
            self._controller.async_restore_calibration()
        self.async_on_remove(
            self._controller.async_add_listener(self.async_write_ha_state)
        )

    @property
    @override
    def is_on(self) -> bool:
        return self._controller.calibration

    @override
    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._controller.async_set_calibration(True)

    @override
    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._controller.async_set_calibration(False)
