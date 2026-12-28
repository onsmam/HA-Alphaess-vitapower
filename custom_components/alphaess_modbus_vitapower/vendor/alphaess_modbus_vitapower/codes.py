"""What the VitaPower's status registers and fault bitmasks mean."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Final

# 0x011C-0x011D, battery warning: bit -> name.
BATTERY_WARNINGS: Final[Mapping[int, str]] = {
    0: "temperature_imbalance",
    1: "over_temperature",
    2: "discharge_low_temperature",
    3: "charge_low_temperature",
    4: "discharge_over_current",
    5: "charge_over_current",
    6: "cell_over_voltage",
    7: "cell_low_voltage",
    8: "software_inconsistency",
    9: "mos_temperature_sensor_error",
    10: "soc_inconsistency",
    11: "bms_communication_lost",
    12: "bms_fan_error",
}

# 0x011E-0x011F, battery fault.
BATTERY_FAULTS: Final[Mapping[int, str]] = {
    0: "temperature_sensor_error",
    1: "mos_error",
    2: "circuit_breaker_open",
    3: "dial_switch_mode_inconsistency",
    4: "slave_battery_communication_lost",
    5: "serial_number_missing",
    6: "master_battery_communication_lost",
    7: "firmware_version_inconsistency",
    8: "multiple_masters",
    9: "mos_high_temperature",
    10: "insulation_fault",
    11: "total_voltage_abnormal",
    12: "mos_feedback_failure",
    13: "precharge_failure",
    14: "17823_communication_failure",
    15: "17841_communication_failure",
    16: "mos_temperature_sensor_error",
}

# 0x043A-0x043B, inverter fault 1.
INVERTER_FAULTS_1: Final[Mapping[int, str]] = {
    0: "grid_ovp",
    1: "grid_uvp",
    2: "grid_ofp",
    3: "grid_ufp",
    4: "phase_locked_fault",
    5: "bus_ovp1",
    6: "bus_ovp2",
    7: "insulation_fault",
    8: "gfci_fault",
    9: "gfci_test_fault",
    10: "grid_relay_fault",
    11: "over_temperature",
    12: "pv_reverse",
    13: "bat_reverse",
    14: "m_s_com_fault",
    15: "display_com_fault",
    16: "chip1_upgrade_fault",
    17: "mppt1_ovp",
    18: "mppt1_sw_ocp",
    19: "mppt1_hw_ocp",
    20: "mppt1_otp",
    21: "mppt2_ovp",
    22: "mppt2_sw_ocp",
    23: "mppt2_hw_ocp",
    24: "mppt2_otp",
    25: "bat_ovp",
    26: "bat_uvp",
    27: "battery_lose",
    28: "bat_otp",
    29: "bat1_charge_ocp",
    30: "bat1_discharge_ocp",
    31: "bat2_charge_ocp",
}

# 0x043C-0x043D, inverter fault 2.
INVERTER_FAULTS_2: Final[Mapping[int, str]] = {
    0: "bat2_discharge_ocp",
    1: "bat1_hw_ocp",
    2: "bat2_hw_ocp",
    3: "inv_otp",
    4: "inv_ovp",
    5: "inv_uvp",
    6: "output_dc_over_current",
    7: "inv_ocp",
    8: "inv_hw_ocp",
    9: "output_dc_over_voltage",
    10: "output_short",
    11: "output_overload",
    12: "apu_uvp",
    13: "bat_relay_fault",
    14: "dc_input_disturbance",
    15: "grid_disturbance",
    16: "grid_unbalance",
    17: "freq_jitter",
    18: "grid_overcurrent",
    19: "grid_current_track_fault",
    20: "backup_ovp",
    21: "dc_bus_unbalance_volt",
    22: "dc_bus_undervolt",
    23: "dc_bus_unbalance_volt2",
    24: "igbt_over_current",
    25: "grid_disturbance2",
    26: "afci_check_protect",
    27: "grid_current_sampling_abnormal",
    28: "dsp_selfcheck",
    29: "grid_short_time_over_current",
    30: "bat_overvolt_hardware_fault",
    31: "zero_ground_fault",
}

# 0x044B-0x044C, inverter extended fault 1.
INVERTER_EXTENDED_FAULTS_1: Final[Mapping[int, str]] = {
    0: "ac_hct_check_failure",
    1: "dci_consistency_failure",
    2: "gfci_consistency_failure",
    3: "relay_device_failure",
    4: "ac_hct_failure",
    5: "ground_i_failure",
    6: "utility_phase_failure",
    7: "utility_loss",
    8: "internal_fan_failure",
    9: "fac_consistency_failure",
    10: "vac_consistency_failure",
    11: "phase_angle_failure",
    12: "dsp_communication_failure",
    13: "eeprom_rw_failure",
    14: "vac_failure",
    15: "fac_failure",
    16: "external_fan_failure",
    17: "afci_device_failure",
    18: "bus_soft_timeout",
    19: "dc_bus_short",
    20: "inv_soft_timeout",
    21: "grid_load_reverse",
    22: "lpe_reverse",
    23: "ems_sci",
    24: "ems_can",
    25: "sps_12v_ref",
    26: "1p5v_ref",
    27: "0p5v_ref",
    28: "ntc_loss",
    29: "inv_hct",
    30: "load_ct",
    31: "pv1_ct",
}

# 0x044D-0x044E, inverter extended fault 2.
INVERTER_EXTENDED_FAULTS_2: Final[Mapping[int, str]] = {
    0: "pv2_ct",
    1: "bat1_ct",
    2: "bat2_ct",
    3: "bypass_relay",
    4: "load_relay",
    5: "npe_relay",
    6: "dci",
    7: "watchdog",
    8: "inv_open_loop",
    9: "sw_consistency",
    10: "n_n_reverse_lost",
    11: "init_fault",
    12: "dsp_b_fault",
    13: "inverter_circuit_abnormal",
    14: "boost_circuit_abnormal",
    15: "data_storage_error",
    16: "parallel_can",
    17: "parallel_sync_signal_wrong",
    18: "parallel_software_differs",
    19: "parallel_module_wrong",
    20: "parallel_negative_power",
    21: "parallel_multiple_masters",
    22: "parallel_turn_on_wrong",
    23: "hardware_version_differs",
    24: "bus_unbalance",
    25: "inv_line_short",
}

# 0x0436-0x0437, inverter warning 1.
INVERTER_WARNINGS_1: Final[Mapping[int, str]] = {
    0: "bat_over_voltage",
    1: "bat_under_voltage",
    2: "output_overload",
    3: "abnormal_temperature_sensor",
    4: "dc_power",
    5: "battery_stops_running",
    6: "over_temperature",
    7: "pv_volt_high",
    8: "bat_open",
    9: "bat_reverse",
    10: "bus_over",
    11: "grid_loss",
    12: "grid_volt",
    13: "grid_freq",
    14: "10min_grid_volt",
    15: "grid_volt_inst_over",
    16: "pe_loss",
    17: "ln_reverse",
    18: "low_temperature",
    19: "gfci",
    20: "iso",
    21: "dci",
    22: "dcv",
    23: "island",
    24: "fan_abnormal",
    25: "n_loss",
    26: "ems_sci",
    27: "ems_can",
    28: "flash_id",
    29: "read_flash",
    30: "write_flash",
    31: "machine_type",
}

# 0x0438-0x0439, inverter warning 2.
INVERTER_WARNINGS_2: Final[Mapping[int, str]] = {
    0: "inv_volt_low",
    1: "inv_over_curr_sw",
    2: "inv_over_curr_hw",
    3: "bst_over_curr_sw",
    4: "bst_over_curr_hw",
    5: "buck_bst_over_curr_sw",
    6: "buck_bst_over_curr_hw",
    7: "bus_under",
    8: "no_pv_input",
    9: "input_power_limit",
    10: "output_power_limit",
    11: "reduce_power_over_freq",
    12: "reduce_power_over_volt",
    13: "reduce_power_over_temp",
    14: "hvrt",
    15: "lvrt",
    16: "ntc_fail",
    17: "grid_waveform_abnormal",
    18: "eps_capacitance_decrease",
    19: "parallel",
    20: "parallel_error_location",
    21: "parallel_avg_overload",
    22: "parallel_module_address_same",
    23: "parallel_online_enter_fail",
    24: "parallel_unbalance_power",
    25: "parallel_turn_on_inconsistent",
    26: "grid_backup_n_lost",
    27: "bat_num_abnormal",
    28: "grid_phase_order_fault",
    29: "dcv_sample_abnormal",
    30: "blackbox_flash_fault",
    31: "rtc_fault",
}

# 0x08D4-0x08D5, system fault.
SYSTEM_FAULTS: Final[Mapping[int, str]] = {
    0: "network_card_fault",
    1: "rtc_fault",
    2: "eeprom_fault",
    3: "inverter_communication_error",
    4: "grid_meter_lost",
    5: "pv_meter_lost",
    6: "bms_lost",
    7: "ups_battery_voltage_low",
    8: "backup_overload",
    9: "inverter_slave_lost",
    10: "inverter_master_lost",
    11: "parallel_communication_error",
    12: "parallel_mode_differs",
    13: "flash_fault",
    14: "sdram_error",
    15: "extension_can_error",
    16: "inverter_type_not_specified",
}

# 0x0440, inverter work mode.
WORK_MODES: Final[Mapping[int, str]] = {
    0: "wait",
    1: "online",
    2: "ups",
    3: "bypass",
    4: "fault",
    5: "dc",
    6: "self_test",
    7: "check",
    8: "update_master",
    9: "update_slave",
    10: "update_arm",
}

# 0x0103, battery status: high byte the charge state, low byte the discharge
# state. 2 in the high byte is forced charging.
CHARGE_STATES: Final[Mapping[int, str]] = {0: "disabled", 1: "enabled", 2: "forced"}
DISCHARGE_STATES: Final[Mapping[int, str]] = {0: "disabled", 1: "enabled"}

# 0x0104, battery relays.
RELAY_STATES: Final[Mapping[int, str]] = {
    0: "open",
    1: "discharge_closed",
    2: "charge_closed",
    3: "closed",
}


def active_codes(value: int | None, table: Mapping[int, str]) -> list[str]:
    """The names of the bits set in ``value``; an unnamed bit as ``bit_N``."""
    if not value:
        return []
    return [table.get(bit, f"bit_{bit}") for bit in range(32) if value >> bit & 1]


def combined_codes(
    pairs: Iterable[tuple[int | None, Mapping[int, str]]],
) -> list[str] | None:
    """The active codes of several bitmasks; ``None`` if none has been read."""
    read = [(value, table) for value, table in pairs if value is not None]
    if not read:
        return None
    return [code for value, table in read for code in active_codes(value, table)]


def format_version(raw: int | None) -> str | None:
    """A BMS-style version number: 102 is ``V1.02``; ``None`` for 0."""
    if not raw:
        return None
    return f"V{raw // 100}.{raw % 100:02d}"
