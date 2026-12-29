"""Sensor platform: current title and last pressed 2.4G shortcut key."""
from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import VidonEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the diagnostic sensors."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        [
            VidonMediaTitleSensor(coordinator, entry),
            VidonLastKeySensor(coordinator, entry),
        ]
    )


class VidonMediaTitleSensor(VidonEntity, SensorEntity):
    """Title reported by ``CMD,get_playinfo,END``."""

    def __init__(self, coordinator: Any, entry: ConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "sensor_media_title",
            translation_key="media_title", icon="mdi:movie-open-outline",
        )

    @property
    def native_value(self) -> str | None:
        title = self.coordinator.data.play_info.get("title")
        return str(title) if title else None


class VidonLastKeySensor(VidonEntity, SensorEntity):
    """Last CUSTOMKEY shortcut pushed by the 2.4G remote."""

    def __init__(self, coordinator: Any, entry: ConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "sensor_last_key",
            translation_key="last_key", icon="mdi:remote",
        )

    @property
    def native_value(self) -> str | None:
        return self.coordinator.data.custom_key
