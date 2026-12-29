"""Notify platform: show a message on the player screen (V8.1 NOTIFYMSG)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.notify import NotifyEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import VidonCommandError
from .entity import VidonEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the on-screen notification entity."""
    async_add_entities([VidonNotify(entry.runtime_data.coordinator, entry)])


class VidonNotify(VidonEntity, NotifyEntity):
    """Send a short text overlay to the player."""

    def __init__(self, coordinator: Any, entry: ConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "notify", translation_key="notify",
            icon="mdi:message-text-outline",
        )

    async def async_send_message(
        self, message: str, title: str | None = None, **kwargs: Any
    ) -> None:
        """Show ``message`` for 3 seconds (protocol default)."""
        text = f"{title} - {message}" if title else message
        # A comma would terminate the command early; use a full-width comma.
        text = text.replace(",", "，").replace("\n", " ")
        payload = f"NOTIFYMSG,{text},END"
        try:
            await self.coordinator.client.async_send(payload)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err
