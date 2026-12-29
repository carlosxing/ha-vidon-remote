"""Remote platform: every key of the 2.4G remote, plus RAW/parameter commands."""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Iterable
from typing import Any

from homeassistant.components.remote import RemoteEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import VidonCommandError, translate_command
from .entity import VidonEntity

_LOGGER = logging.getLogger(__name__)
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the VIDON remote entity."""
    async_add_entities([VidonRemote(entry.runtime_data.coordinator, entry)])


class VidonRemote(VidonEntity, RemoteEntity):
    """Remote entity backed by the V8.1 TCP command table."""

    def __init__(self, coordinator: Any, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "remote")

    @property
    def is_on(self) -> bool:
        """Reflect the real standby status reported by the player."""
        return self.coordinator.data.power is not False

    async def _send_key(self, command: str) -> None:
        try:
            await self.coordinator.client.async_send_command(command)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._send_key("power_on")
        self.coordinator.data.power = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send_key("stand_by")
        self.coordinator.data.power = False
        self.async_write_ha_state()

    async def async_send_command(
        self,
        command: Iterable[str],
        num_repeats: int = 1,
        delay_secs: float = 0,
        **kwargs: Any,
    ) -> None:
        """Send one or more commands, with repeats and optional delay.

        Unknown commands raise a visible error instead of being silently
        dropped (a bug in v1 made several YAML buttons do nothing).
        """
        client = self.coordinator.client
        for _ in range(max(1, num_repeats)):
            for item in command:
                payload = translate_command(item)
                if payload is None:
                    raise HomeAssistantError(
                        f"Unknown VIDON command '{item}'. Use a key name, "
                        "RAW:<payload>, ratio:<code>, display:<code>, "
                        "notify:<text>, play:<path>, seek:<seconds> or chapter:<n>."
                    )
                try:
                    await client.async_send(payload)
                except VidonCommandError as err:
                    raise HomeAssistantError(str(err)) from err
                if delay_secs and delay_secs > 0:
                    await asyncio.sleep(min(float(delay_secs), 10))
