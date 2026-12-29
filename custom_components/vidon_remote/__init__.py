"""The VIDON player network control integration."""
from __future__ import annotations

import logging
from dataclasses import dataclass

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .api import VidonClient, VidonCommandError, VidonConnectionError
from .const import (
    CONF_ENABLE_PUSH_EVENTS,
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_TIMEOUT,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    SERVICE_SET_TARGET,
)
from .coordinator import VidonCoordinator

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.empty_config_schema


PLATFORMS: list[str] = [
    "remote",
    "media_player",
    "button",
    "select",
    "notify",
    "sensor",
]


@dataclass
class VidonRuntimeData:
    """Objects shared by all platforms of one config entry."""

    client: VidonClient
    coordinator: VidonCoordinator


VidonConfigEntry = ConfigEntry[VidonRuntimeData]

SET_TARGET_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): cv.string,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=65535)
        ),
        vol.Optional("entry_id"): cv.string,
    }
)


def _async_register_services(hass: HomeAssistant) -> None:
    """Register the IP-switch service once, regardless of setup order."""
    if hass.services.has_service(DOMAIN, SERVICE_SET_TARGET):
        return

    async def async_set_target(call: ServiceCall) -> None:
        """Point one or all config entries at a different LAN player."""
        host = str(call.data[CONF_HOST]).strip()
        port = int(call.data.get(CONF_PORT, DEFAULT_PORT))
        entry_id = call.data.get("entry_id")
        entries = hass.config_entries.async_entries(DOMAIN)
        if entry_id:
            entries = [entry for entry in entries if entry.entry_id == entry_id]
        if not entries:
            raise HomeAssistantError("No VIDON player config entry was found")
        for entry in entries:
            runtime = getattr(entry, "runtime_data", None)
            if runtime is None:
                continue
            try:
                await runtime.coordinator.async_switch_target(host, port)
            except (VidonConnectionError, VidonCommandError) as err:
                raise HomeAssistantError(
                    f"Could not switch {entry.title} to {host}:{port}: {err}"
                ) from err

    hass.services.async_register(
        DOMAIN, SERVICE_SET_TARGET, async_set_target, schema=SET_TARGET_SCHEMA
    )


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register integration services."""
    _async_register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: VidonConfigEntry) -> bool:
    """Set up VIDON player from a config entry."""
    _async_register_services(hass)
    host = entry.data[CONF_HOST]
    port = int(entry.data.get(CONF_PORT, DEFAULT_PORT))
    options = entry.options

    client = VidonClient(host, port, float(options.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)))
    coordinator = VidonCoordinator(
        hass,
        entry,
        client,
        int(options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)),
        bool(options.get(CONF_ENABLE_PUSH_EVENTS, True)),
    )

    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryNotReady:
        await client.async_close()
        raise

    entry.runtime_data = VidonRuntimeData(client=client, coordinator=coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: VidonConfigEntry) -> bool:
    """Unload a config entry and release the TCP connection."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.coordinator.async_close()
    return unloaded


async def async_reload_entry(hass: HomeAssistant, entry: VidonConfigEntry) -> None:
    """Reload after options changed."""
    await hass.config_entries.async_reload(entry.entry_id)
