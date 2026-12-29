"""State coordinator for VIDON players (protocol V8.1)."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import asdict, dataclass, field
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import VidonClient, VidonCommandError, VidonConnectionError
from .const import (
    CMD_PLAYBACK_STATUS,
    CMD_PLAY_INFO,
    CMD_SOFTWARE_INFO,
    CMD_STANDBY_STATUS,
    CUSTOM_KEY_NAMES,
    DOMAIN,
    EVENT_CUSTOM_KEY,
    RESP_PLAYBACK_STATES,
    RESP_PLAY_INFO,
    RESP_SOFTWARE_INFO,
    RESP_STANDBY_STATUS,
)

_LOGGER = logging.getLogger(__name__)


@dataclass
class VidonData:
    """Snapshot of the player state."""

    online: bool = False
    power: bool | None = None
    playback: str | None = None
    software: dict[str, Any] = field(default_factory=dict)
    play_info: dict[str, Any] = field(default_factory=dict)
    custom_key: str | None = None


def _parse_json_payload(message: str, tag: str) -> dict[str, Any]:
    """Extract the JSON object from ``NOTIFY,TAG({...}),END`` frames."""
    marker = f"{tag}("
    start = message.find(marker)
    if start < 0:
        return {}
    body = message[start + len(marker):]
    end = body.rfind("),END")
    if end < 0:
        end = body.rfind(")")
    if end < 0:
        return {}
    body = body[:end]
    try:
        parsed = json.loads(body)
        return parsed if isinstance(parsed, dict) else {}
    except (json.JSONDecodeError, ValueError):
        # V8.1 contains a malformed PLAYINFO example in the printed document;
        # fall back to the most useful field.
        title = re.search(r'"title"\s*:\s*"([^"]*)"', body)
        _LOGGER.debug("VIDON: %s payload is not strict JSON", tag)
        return {"title": title.group(1)} if title else {}


def _parse_playback(message: str) -> str | None:
    if "NOTIFY,PLAY,END" in message:
        return "playing"
    if "NOTIFY,PAUSE,END" in message:
        return "paused"
    if "NOTIFY,STOP,END" in message or "NOTIFY,PREPARE,END" in message:
        return "idle"
    return None


class VidonCoordinator(DataUpdateCoordinator[VidonData]):
    """Poll the player and react to unsolicited push frames."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: VidonClient,
        scan_interval: int,
        enable_push_events: bool = True,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {entry.title}",
            update_interval=timedelta(seconds=scan_interval),
            config_entry=entry,
        )
        self.client = client
        self.entry = entry
        self.enable_push_events = enable_push_events
        self.data = VidonData()
        client.add_push_listener(self._handle_push)

    async def async_close(self) -> None:
        """Detach listeners and close the socket on unload."""
        self.client.remove_push_listener(self._handle_push)
        await self.client.async_close()

    async def async_switch_target(self, host: str, port: int) -> None:
        """Point this entry at another player and refresh its state."""
        await self.client.async_switch_target(host, port)
        # Device model / firmware belong to the previous player: discard them.
        self.data = VidonData()
        await self.async_refresh()

    async def _query(self, payload: str, expect: tuple[str, ...]) -> str | None:
        try:
            return await self.client.async_send(
                payload, expect=expect, timeout=self.client.timeout
            )
        except VidonCommandError as err:
            _LOGGER.debug("VIDON query %s failed: %s", payload, err)
            return None

    async def _async_update_data(self) -> VidonData:
        """Fetch power, playback and device information."""
        try:
            await self.client.async_connect()
        except VidonConnectionError as err:
            raise UpdateFailed(str(err)) from err

        data = VidonData(
            online=True,
            power=self.data.power,
            playback=self.data.playback,
            software=dict(self.data.software),
            play_info=dict(self.data.play_info),
            custom_key=self.data.custom_key,
        )

        response = await self._query(CMD_STANDBY_STATUS, (RESP_STANDBY_STATUS,))
        if response:
            # V8.1: standby_on means powered on, standby_off means standby.
            data.power = "standby_on" in response

        response = await self._query(CMD_PLAYBACK_STATUS, RESP_PLAYBACK_STATES)
        if response:
            data.playback = _parse_playback(response) or data.playback

        if not data.software:
            response = await self._query(CMD_SOFTWARE_INFO, (RESP_SOFTWARE_INFO,))
            if response:
                data.software = _parse_json_payload(response, RESP_SOFTWARE_INFO)

        response = await self._query(CMD_PLAY_INFO, (RESP_PLAY_INFO,))
        if response:
            data.play_info = _parse_json_payload(response, RESP_PLAY_INFO) or data.play_info

        return data

    def _handle_push(self, message: str) -> None:
        """Handle unsolicited frames (2.4G remote shortcuts and state changes)."""
        data = asdict(self.data)
        changed = False

        match = re.match(r"CUSTOMKEY,(KEY\d+),END", message)
        if match:
            key = match.group(1)
            command = CUSTOM_KEY_NAMES.get(key, key.lower())
            data["custom_key"] = command
            changed = True
            if self.enable_push_events:
                self.hass.bus.async_fire(
                    EVENT_CUSTOM_KEY,
                    {"key": key, "command": command, "entry_id": self.entry.entry_id},
                )
                _LOGGER.debug("VIDON remote shortcut pushed: %s (%s)", key, command)

        if RESP_STANDBY_STATUS in message:
            data["power"] = "standby_on" in message
            changed = True
        playback = _parse_playback(message)
        if playback:
            data["playback"] = playback
            changed = True

        if changed:
            data["online"] = True
            self.async_set_updated_data(VidonData(**data))
