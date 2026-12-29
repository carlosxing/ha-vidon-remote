"""Constants for the VIDON player network control integration.

Protocol reference: 威动播放器网络控制命令 V8.1 (TCP, port 33080).
Remote layout reference: 新版2.4G遥控器按键及配对说明.

Commands are case sensitive and are sent verbatim as UTF-8/ASCII strings.
"""
from __future__ import annotations

import re

DOMAIN = "vidon_remote"
MANUFACTURER = "北京威动科技有限公司"
DEFAULT_NAME = "VIDON player"

DEFAULT_PORT = 33080
DEFAULT_TIMEOUT = 3.0
DEFAULT_SCAN_INTERVAL = 20

CONF_HOST = "host"
CONF_PORT = "port"
CONF_NAME = "name"
CONF_TIMEOUT = "timeout"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_ENABLE_PUSH_EVENTS = "enable_push_events"
CONF_TARGETS = "targets"
CONF_ENTITY_PREFIX = "entity_prefix"

DEFAULT_TARGETS = ""
DEFAULT_ENTITY_PREFIX = "vidon_player"
SERVICE_SET_TARGET = "set_target"
EVENT_CUSTOM_KEY = "vidon_remote_custom_key"


def normalize_entity_prefix(value: str | None) -> str:
    """Return a safe, lowercase object-id prefix for entity ids.

    Kept in one place so every platform derives ids identically. Chinese
    device names stay in the UI only; they never leak into entity ids.
    """
    cleaned = re.sub(r"[^a-z0-9_]+", "_", (value or "").lower()).strip("_")
    return cleaned or DEFAULT_ENTITY_PREFIX

# ---------------------------------------------------------------------------
# Complete key command table (V8.1, pages 1-4)
# Keys are lowercase, stable, HA-facing command names. Values are the exact
# strings sent to TCP 33080. Never rename a key: automations refer to it.
# ---------------------------------------------------------------------------
KEY_COMMANDS: dict[str, str] = {
    # Navigation
    "back": "CMD,keycode_back,END",
    "up": "CMD,keycode_dpad_up,END",
    "down": "CMD,keycode_dpad_down,END",
    "left": "CMD,keycode_dpad_left,END",
    "right": "CMD,keycode_dpad_right,END",
    "ok": "CMD,keycode_dpad_center,END",
    "menu": "CMD,keycode_menu,END",
    "info": "CMD,keycode_info,END",
    "home": "CMD,keycode_home,END",
    # Long press / release
    "start_left": "CMD,keycode_dpad_start_left,END",
    "stop_left": "CMD,keycode_dpad_stop_left,END",
    "start_right": "CMD,keycode_dpad_start_right,END",
    "stop_right": "CMD,keycode_dpad_stop_right,END",
    "start_up": "CMD,keycode_dpad_start_up,END",
    "stop_up": "CMD,keycode_dpad_stop_up,END",
    "start_down": "CMD,keycode_dpad_start_down,END",
    "stop_down": "CMD,keycode_dpad_stop_down,END",
    # Volume and mute
    "volume_up": "CMD,keycode_volume_up,END",
    "volume_down": "CMD,keycode_volume_down,END",
    "mute_on": "CMD,keycode_mute_on,END",
    "mute_off": "CMD,keycode_mute_off,END",
    "mute_toggle": "CMD,keycode_mute_toggle,END",
    # Playback
    "play": "CMD,keycode_media_play,END",
    "pause": "CMD,keycode_media_pause,END",
    "stop": "CMD,keycode_media_stop,END",
    "skip_rev": "CMD,keycode_skip_rev,END",
    "skip_fwd": "CMD,keycode_skip_fwd,END",
    # Numbers and input
    "number_0": "CMD,keycode_number_0,END",
    "number_1": "CMD,keycode_number_1,END",
    "number_2": "CMD,keycode_number_2,END",
    "number_3": "CMD,keycode_number_3,END",
    "number_4": "CMD,keycode_number_4,END",
    "number_5": "CMD,keycode_number_5,END",
    "number_6": "CMD,keycode_number_6,END",
    "number_7": "CMD,keycode_number_7,END",
    "number_8": "CMD,keycode_number_8,END",
    "number_9": "CMD,keycode_number_9,END",
    "dot": "CMD,keycode_dot,END",
    "del": "CMD,keycode_del,END",
    # Picture, subtitle, audio
    "subtitle": "CMD,keycode_subtitle,END",
    "audio": "CMD,keycode_audio,END",
    "ratio": "CMD,keycode_ratio,END",
    "resolution": "CMD,keycode_resolution,END",
    "setup": "CMD,keycode_setup,END",
    # Power
    "power_on": "CMD,keycode_on,END",
    "stand_by": "CMD,keycode_off,END",
    "power_toggle": "CMD,keycode_power,END",
    "reboot": "CMD,keycode_reboot,END",
    # Colour keys
    "red": "CMD,keycode_program_a,END",
    "green": "CMD,keycode_program_b,END",
    "yellow": "CMD,keycode_program_c,END",
    "blue": "CMD,keycode_program_d,END",
    # Scene / shortcut keys
    "light": "CMD,keycode_light,END",
    "room_off": "CMD,keycode_roomoff,END",
    "ktv": "CMD,keycode_ktv,END",
    "music": "CMD,keycode_music,END",
    "movie": "CMD,keycode_movie,END",
    "custom1": "CMD,keycode_custom1,END",
    "custom2": "CMD,keycode_custom2,END",
    "custom3": "CMD,keycode_custom3,END",
}

# Every V8.1 key gets its own button entity and ALL of them are enabled by
# default. Hiding commonly used keys (navigation, volume, playback) in the
# entity registry was a mistake in 2.1.x: it made the remote look broken in
# Home Assistant. Use the dashboard layout to keep the UI tidy instead.
ALL_BUTTON_KEYS: tuple[str, ...] = tuple(KEY_COMMANDS)

# The two groups below are kept for documentation / dashboard grouping only.
# They no longer control whether an entity is created or enabled.
CORE_BUTTON_KEYS: tuple[str, ...] = (
    "home", "back", "menu", "info", "subtitle", "audio", "ratio",
    "resolution", "setup", "del", "red", "green", "yellow", "blue",
)
EXTRA_BUTTON_KEYS: tuple[str, ...] = (
    *(f"number_{i}" for i in range(10)), "dot",
    "ktv", "music", "movie", "custom1", "custom2", "custom3",
    "light", "room_off", "reboot", "power_toggle", "power_on", "stand_by",
    "start_left", "stop_left", "start_right", "stop_right",
    "start_up", "stop_up", "start_down", "stop_down",
)

# ---------------------------------------------------------------------------
# Parameterised commands (V8.1, pages 2-3, 6, 9)
# ---------------------------------------------------------------------------
RATIO_CODES: dict[str, str] = {
    "fullscreen": "0",
    "original": "1",
    "widescreen_16_9": "2",
    "standard_4_3": "3",
    "scale": "4",
    "cinemascope_2_35": "6",
    "stretch": "8",
}
DISPLAY_CODES: dict[str, str] = {
    "auto": "0",
    "3d": "1",
    "2d": "2",
    "2d_alt": "3",
    "sbs_to_3d": "4",
    "tab_to_3d": "5",
    "sbs_to_2d": "6",
    "tab_to_2d": "7",
}

# ---------------------------------------------------------------------------
# Information requests (V8.1, page 5). The player answers with NOTIFY,...END.
# NOTE: V8.1 prints "CMD, GET_STATUS,END" with a space while every other
# command has none. We follow the uniform form here; see PROTOCOL.md.
# ---------------------------------------------------------------------------
CMD_SOFTWARE_INFO = "CMD,keycode_softwareinfo,END"
CMD_STANDBY_STATUS = "CMD,get_standbyStatus,END"
CMD_PLAYBACK_STATUS = "CMD,GET_STATUS,END"
CMD_PLAY_INFO = "CMD,get_playinfo,END"

RESP_SOFTWARE_INFO = "SOFTWAREINFO"
RESP_STANDBY_STATUS = "STANDBYSTATUS"
RESP_PLAY_INFO = "PLAYINFO"
RESP_PLAYBACK_STATES = ("NOTIFY,PLAY,END", "NOTIFY,PAUSE,END", "NOTIFY,STOP,END", "NOTIFY,PREPARE,END")

# 2.4G remote feedback: the player pushes these when a shortcut key is pressed.
CUSTOM_KEY_NAMES: dict[str, str] = {
    "KEY1": "ktv",
    "KEY2": "music",
    "KEY3": "movie",
    "KEY4": "custom1",
    "KEY5": "custom2",
    "KEY6": "custom3",
    "KEY7": "light",
    "KEY8": "room_off",
}

# Icons for button entities (icons.json also covers the default entity icons).
BUTTON_ICONS: dict[str, str] = {
    # Navigation / OK
    "up": "mdi:chevron-up",
    "down": "mdi:chevron-down",
    "left": "mdi:chevron-left",
    "right": "mdi:chevron-right",
    "ok": "mdi:checkbox-blank-circle-outline",
    # Volume / mute
    "volume_up": "mdi:volume-plus",
    "volume_down": "mdi:volume-minus",
    "mute_on": "mdi:volume-mute",
    "mute_off": "mdi:volume-high",
    "mute_toggle": "mdi:volume-low",
    # Playback
    "play": "mdi:play",
    "pause": "mdi:pause",
    "stop": "mdi:stop",
    "skip_rev": "mdi:skip-previous",
    "skip_fwd": "mdi:skip-next",
    "home": "mdi:home",
    "back": "mdi:arrow-u-left-top",
    "menu": "mdi:menu",
    "info": "mdi:information-outline",
    "subtitle": "mdi:subtitles-outline",
    "audio": "mdi:music-note",
    "ratio": "mdi:aspect-ratio",
    "resolution": "mdi:monitor",
    "setup": "mdi:cog",
    "del": "mdi:backspace",
    "red": "mdi:circle",
    "green": "mdi:circle",
    "yellow": "mdi:circle",
    "blue": "mdi:circle",
    "dot": "mdi:circle-small",
    "ktv": "mdi:microphone-variant",
    "music": "mdi:music",
    "movie": "mdi:movie",
    "custom1": "mdi:numeric-1-box",
    "custom2": "mdi:numeric-2-box",
    "custom3": "mdi:numeric-3-box",
    "light": "mdi:lightbulb",
    "room_off": "mdi:exit-run",
    "reboot": "mdi:restart",
    "power_toggle": "mdi:power",
    "power_on": "mdi:power-on",
    "stand_by": "mdi:power-standby",
    # Number pad
    "number_0": "mdi:numeric-0",
    "number_1": "mdi:numeric-1",
    "number_2": "mdi:numeric-2",
    "number_3": "mdi:numeric-3",
    "number_4": "mdi:numeric-4",
    "number_5": "mdi:numeric-5",
    "number_6": "mdi:numeric-6",
    "number_7": "mdi:numeric-7",
    "number_8": "mdi:numeric-8",
    "number_9": "mdi:numeric-9",
    # Press-and-hold / release
    "start_left": "mdi:arrow-left-bold",
    "stop_left": "mdi:arrow-left-bold-outline",
    "start_right": "mdi:arrow-right-bold",
    "stop_right": "mdi:arrow-right-bold-outline",
    "start_up": "mdi:arrow-up-bold",
    "stop_up": "mdi:arrow-up-bold-outline",
    "start_down": "mdi:arrow-down-bold",
    "stop_down": "mdi:arrow-down-bold-outline",
}

# ---------------------------------------------------------------------------
# Multi-device targets.
#
# One config entry owns one set of entities. Options can list additional
# players as ``Name=IP[:port]`` lines; the "Control target" select then points
# that same set of entities at a different player without recreating anything.
# Alternatively, add one config entry per player (the standard HA way).
# ---------------------------------------------------------------------------
def parse_targets(
    raw: str, default_name: str, default_host: str, default_port: int
) -> list[dict[str, object]]:
    """Parse ``Name=IP[:port]`` lines into target descriptors."""
    targets: list[dict[str, object]] = [
        {"name": default_name, "host": default_host, "port": default_port}
    ]
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, address = (part.strip() for part in line.split("=", 1))
        if not name or not address:
            continue
        if ":" in address:
            host, _, port_text = address.rpartition(":")
            try:
                port = int(port_text)
            except ValueError:
                continue
        else:
            host, port = address, DEFAULT_PORT
        if not host or not 1 <= port <= 65535:
            continue
        targets.append({"name": name, "host": host, "port": port})
    return targets
