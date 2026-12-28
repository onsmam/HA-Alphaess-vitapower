"""Tests for the AlphaESS VitaPower sensor platform."""

from datetime import timedelta
from unittest.mock import MagicMock, patch

from freezegun.api import FrozenDateTimeFactory
from modbus_connection.mock import MockModbusConnection
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    mock_restore_cache_with_extra_data,
    snapshot_platform,
)
from syrupy.assertion import SnapshotAssertion

from custom_components.alphaess_modbus_vitapower.const import SCAN_INTERVAL
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er

from . import MOCK_UNIT_ID

DISCHARGED_TODAY = "sensor.vitapower_energy_discharged_today"
CHARGED_TODAY = "sensor.vitapower_energy_charged_from_grid_today"
# Home Assistant's tests run in US/Pacific.
LATE_EVENING = "2026-11-29 23:59:50-08:00"


@pytest.mark.usefixtures("entity_registry_enabled_by_default")
async def test_all_entities(
    hass: HomeAssistant,
    snapshot: SnapshotAssertion,
    entity_registry: er.EntityRegistry,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
) -> None:
    """Test all sensors match their snapshot."""
    with patch(
        "custom_components.alphaess_modbus_vitapower.PLATFORMS",
        [Platform.SENSOR],
    ):
        mock_config_entry.add_to_hass(hass)
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)


async def test_disabled_by_default(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    init_integration: MockConfigEntry,
) -> None:
    """Test the rarely needed limits start disabled."""
    for entity_id in (
        "sensor.vitapower_maximum_charge_current",
        "sensor.vitapower_maximum_feed_in",
        "sensor.vitapower_dispatch_duration",
    ):
        entry = entity_registry.async_get(entity_id)
        assert entry is not None, entity_id
        assert entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def _poll(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    freezer.tick(timedelta(seconds=SCAN_INTERVAL))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_daily_energy(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_connection: MockModbusConnection,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
) -> None:
    """Test the daily counters count from setup, and from 0 after midnight."""
    freezer.move_to(LATE_EVENING)
    mock_config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    holding = mock_connection.for_unit(MOCK_UNIT_ID).holding

    # The lifetime counter reads 0.9 kWh: nothing yet today.
    assert hass.states.get(DISCHARGED_TODAY).state == "0.0"
    assert hass.states.get(CHARGED_TODAY).state == "0.0"

    holding[0x0123] = 12  # 1.2 kWh
    holding[0x0125] = 5  # 0.5 kWh
    await _poll(hass, freezer)
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(0.3)
    assert float(hass.states.get(CHARGED_TODAY).state) == pytest.approx(0.5)

    # Midnight passes with the next poll.
    await _poll(hass, freezer)
    assert hass.states.get(DISCHARGED_TODAY).state == "0.0"
    assert hass.states.get(CHARGED_TODAY).state == "0.0"

    holding[0x0123] = 14
    await _poll(hass, freezer)
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(0.2)


async def test_daily_energy_counter_starts_over(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_connection: MockModbusConnection,
    init_integration: MockConfigEntry,
) -> None:
    """Test a lifetime counter that starts over keeps what today counted."""
    holding = mock_connection.for_unit(MOCK_UNIT_ID).holding
    holding[0x0123] = 12
    await _poll(hass, freezer)
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(0.3)

    # Another inverter: its counter starts from 0.
    holding[0x0123] = 0
    await _poll(hass, freezer)
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(0.3)

    holding[0x0123] = 2
    await _poll(hass, freezer)
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        # Same day: carries on from where the day started.
        ("2026-11-29", 0.4),
        # Restarted on a later day: counts from where the counter was last seen.
        ("2026-11-28", 0.2),
    ],
)
async def test_daily_energy_restored(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_config_entry: MockConfigEntry,
    mock_get_unit: MagicMock,
    day: str,
    expected: float,
) -> None:
    """Test the daily counter carries on after a restart."""
    freezer.move_to("2026-11-29 12:00:00-08:00")
    mock_restore_cache_with_extra_data(
        hass,
        [
            (
                State(DISCHARGED_TODAY, "0.2"),
                {"day": day, "start": 0.5, "last_total": 0.7},
            )
        ],
    )
    mock_config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # The lifetime counter now reads 0.9 kWh.
    assert float(hass.states.get(DISCHARGED_TODAY).state) == pytest.approx(expected)


async def test_status_and_identity(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    mock_connection: MockModbusConnection,
    init_integration: MockConfigEntry,
) -> None:
    """Test the decoded status sensors and what the battery says it is."""
    assert hass.states.get("sensor.vitapower_work_mode").state == "online"
    assert hass.states.get("sensor.vitapower_charge_state").state == "enabled"
    assert hass.states.get("sensor.vitapower_battery_relays").state == "closed"
    assert hass.states.get("sensor.vitapower_bms_firmware").state == "V1.02"
    assert hass.states.get("sensor.vitapower_arm_firmware").state == "V0.025"
    assert hass.states.get("sensor.vitapower_reactive_power").state == "-15"
    # One sensor per module that reports a serial number.
    assert (
        hass.states.get("sensor.vitapower_battery_module_2_serial_number").state
        == "MODREDACTED00002"
    )
    assert hass.states.get("sensor.vitapower_battery_module_3_serial_number") is None

    holding = mock_connection.for_unit(MOCK_UNIT_ID).holding
    holding[0x0440] = 4  # fault mode
    holding[0x0103] = 0x0201  # forced charging
    await _poll(hass, freezer)

    assert hass.states.get("sensor.vitapower_work_mode").state == "fault"
    assert hass.states.get("sensor.vitapower_charge_state").state == "forced"
