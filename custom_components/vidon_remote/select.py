"""Select platform: aspect ratio, playback display mode and control target."""
from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import VidonCommandError, VidonConnectionError
from .const import (
    CONF_HOST,
    CONF_NAME,
    CONF_PORT,
    CONF_TARGETS,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEFAULT_TARGETS,
    DISPLAY_CODES,
    RATIO_CODES,
    parse_targets,
)
from .entity import VidonEntity

PARALLEL_UPDATES = 0

_SELECTS = {
    "ratio": (RATIO_CODES, "RATIOPLAY"),
    "display": (DISPLAY_CODES, "CHECKDISPLAY"),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up selects, including the target switch when multiple players exist."""
    coordinator = entry.runtime_data.coordinator
    entities: list[SelectEntity] = [
        VidonSelect(coordinator, entry, key) for key in _SELECTS
    ]
    targets = parse_targets(
        str(entry.options.get(CONF_TARGETS, DEFAULT_TARGETS) or ""),
        str(entry.data.get(CONF_NAME, DEFAULT_NAME)),
        str(entry.data[CONF_HOST]),
        int(entry.data.get(CONF_PORT, DEFAULT_PORT)),
    )
    if len(targets) > 1:
        entities.append(VidonTargetSelect(coordinator, entry, targets))
    async_add_entities(entities)


class VidonSelect(VidonEntity, SelectEntity):
    """Send a parameterised command when an option is chosen."""

    def __init__(self, coordinator: Any, entry: ConfigEntry, kind: str) -> None:
        super().__init__(coordinator, entry, f"select_{kind}", translation_key=kind)
        self._kind = kind
        self._attr_options = list(_SELECTS[kind][0])
        # The protocol has no "get current ratio/mode" command. Start from the
        # documented default so the UI shows a readable value instead of
        # "Unknown"; the value is an assumption until the user picks an option.
        self._attr_current_option = self._attr_options[0]

    async def async_select_option(self, option: str) -> None:
        codes, command = _SELECTS[self._kind]
        if option not in codes:
            raise HomeAssistantError(f"Unknown option: {option}")
        payload = f"{command},{codes[option]},END"
        try:
            await self.coordinator.client.async_send(payload)
        except VidonCommandError as err:
            raise HomeAssistantError(str(err)) from err
        self._attr_current_option = option
        self.async_write_ha_state()


class VidonTargetSelect(VidonEntity, SelectEntity):
    """Pick which LAN player this set of entities controls.

    Entity ids stay stable, so dashboards and automations do not need to
    change when the target changes. The choice is runtime-only: a restart or
    options reload returns to the player configured in the config entry.
    """

    def __init__(
        self,
        coordinator: Any,
        entry: ConfigEntry,
        targets: list[dict[str, object]],
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            "select_target",
            translation_key="target",
            icon="mdi:play-network-outline",
        )
        self._targets: dict[str, tuple[str, int]] = {
            str(target["name"]): (str(target["host"]), int(target["port"]))
            for target in targets
        }
        self._attr_options = list(self._targets)
        self._selected: str | None = None

    @property
    def available(self) -> bool:
        """Stay usable when the current player is offline, so it can be changed."""
        return True

    @property
    def current_option(self) -> str | None:
        """Reflect the real TCP target, even when the service switched it.

        ``vidon_remote.set_target`` and the dropdown both change the same
        client, so the dropdown must not keep showing a stale selection.
        """
        current = (self.coordinator.client.host, self.coordinator.client.port)
        if self._selected and self._targets.get(self._selected) == current:
            return self._selected
        for name, target in self._targets.items():
            if target == current:
                return name
        return next(iter(self._targets), None)

    async def async_select_option(self, option: str) -> None:
        if option not in self._targets:
            raise HomeAssistantError(f"Unknown VIDON player: {option}")
        host, port = self._targets[option]
        try:
            await self.coordinator.async_switch_target(host, port)
        except (VidonConnectionError, VidonCommandError) as err:
            raise HomeAssistantError(
                f"Could not switch to {option} ({host}:{port}): {err}"
            ) from err
        self._selected = option
        self.async_write_ha_state()
