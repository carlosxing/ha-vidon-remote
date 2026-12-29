"""Button platform: one entity per physical key on the 2.4G remote."""
from __future__ import annotations

from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import VidonCommandError
from .const import ALL_BUTTON_KEYS, BUTTON_ICONS
from .entity import VidonEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create one enabled button entity for every key in the V8.1 table.

    All 60 keys are deliberately enabled by default: navigation, volume and
    playback keys are the ones people use most, and hiding them in the entity
    registry made the remote look broken. Tidy UI is a dashboard concern, not
    an entity-registry concern.
    """
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        [VidonButton(coordinator, entry, key) for key in ALL_BUTTON_KEYS]
    )


class VidonButton(VidonEntity, ButtonEntity):
    """A single press of one remote key."""

    def __init__(
        self,
        coordinator: Any,
        entry: ConfigEntry,
        key: str,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            f"button_{key}",
            translation_key=key,
            icon=BUTTON_ICONS.get(key),
        )
        self._command = key

    async def async_press(self) -> None:
        try:
            await self.coordinator.client.async_send_command(self._command)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err
