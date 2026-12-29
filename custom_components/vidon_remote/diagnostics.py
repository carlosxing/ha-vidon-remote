"""Diagnostics for VIDON player (IP address is redacted)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_HOST, CONF_TARGETS

TO_REDACT = {CONF_HOST, CONF_TARGETS}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return a redacted snapshot for troubleshooting."""
    runtime = entry.runtime_data
    coordinator = runtime.coordinator
    state = coordinator.data
    return {
        "entry": {
            "title": entry.title,
            "entry_id": entry.entry_id,
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        },
        "connection": {
            "connected": runtime.client.connected,
            "last_error": runtime.client.last_error,
            "port": runtime.client.port,
        },
        "state": {
            "online": state.online,
            "power": state.power,
            "playback": state.playback,
            "software": state.software,
            "media_title": state.play_info.get("title"),
            "last_custom_key": state.custom_key,
            "last_update_success": coordinator.last_update_success,
        },
    }
