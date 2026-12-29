"""Media player platform for VIDON players (protocol V8.1)."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import VidonCommandError, translate_command
from .entity import VidonEntity

_LOGGER = logging.getLogger(__name__)
PARALLEL_UPDATES = 0

_STATE_MAP = {
    "playing": MediaPlayerState.PLAYING,
    "paused": MediaPlayerState.PAUSED,
    "idle": MediaPlayerState.IDLE,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the VIDON media player entity."""
    async_add_entities([VidonMediaPlayer(entry.runtime_data.coordinator, entry)])


class VidonMediaPlayer(VidonEntity, MediaPlayerEntity):
    """Player with real power/playback state from the coordinator."""

    _attr_supported_features = (
        MediaPlayerEntityFeature.TURN_ON
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.PLAY
        | MediaPlayerEntityFeature.PAUSE
        | MediaPlayerEntityFeature.STOP
        | MediaPlayerEntityFeature.PREVIOUS_TRACK
        | MediaPlayerEntityFeature.NEXT_TRACK
        | MediaPlayerEntityFeature.VOLUME_STEP
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.PLAY_MEDIA
    )

    def __init__(self, coordinator: Any, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "media_player")
        self._muted = False

    @property
    def state(self) -> MediaPlayerState:
        """Return the real playback state, or OFF when in standby."""
        data = self.coordinator.data
        if data.power is False:
            return MediaPlayerState.OFF
        return _STATE_MAP.get(data.playback or "", MediaPlayerState.IDLE)

    @property
    def is_volume_muted(self) -> bool:
        """The protocol has mute_on/mute_off but no mute query command."""
        return self._muted

    @property
    def media_title(self) -> str | None:
        title = self.coordinator.data.play_info.get("title")
        return str(title) if title else None

    async def _send_key(self, command: str) -> None:
        try:
            await self.coordinator.client.async_send_command(command)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err

    async def async_turn_on(self) -> None:
        await self._send_key("power_on")
        self.coordinator.data.power = True
        self.async_write_ha_state()

    async def async_turn_off(self) -> None:
        await self._send_key("stand_by")
        self.coordinator.data.power = False
        self.async_write_ha_state()

    async def async_media_play(self) -> None:
        await self._send_key("play")
        self.coordinator.data.playback = "playing"
        self.async_write_ha_state()

    async def async_media_pause(self) -> None:
        await self._send_key("pause")
        self.coordinator.data.playback = "paused"
        self.async_write_ha_state()

    async def async_media_stop(self) -> None:
        await self._send_key("stop")
        self.coordinator.data.playback = "idle"
        self.async_write_ha_state()

    async def async_media_next_track(self) -> None:
        await self._send_key("skip_fwd")

    async def async_media_previous_track(self) -> None:
        await self._send_key("skip_rev")

    async def async_volume_up(self) -> None:
        await self._send_key("volume_up")

    async def async_volume_down(self) -> None:
        await self._send_key("volume_down")

    async def async_mute_volume(self, mute: bool) -> None:
        await self._send_key("mute_on" if mute else "mute_off")
        self._muted = mute
        self.async_write_ha_state()

    async def async_play_media(
        self, media_type: str, media_id: str, **kwargs: Any
    ) -> None:
        """Play a file path on the player: ``PLAY,<path>,END`` (V8.1 5.1.1)."""
        payload = translate_command(f"play:{media_id}")
        if payload is None:
            raise HomeAssistantError("A media path is required")
        try:
            await self.coordinator.client.async_send(payload)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err
