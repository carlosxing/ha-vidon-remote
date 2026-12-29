"""Base entity for VIDON player platforms."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_ENTITY_PREFIX,
    DOMAIN,
    MANUFACTURER,
    normalize_entity_prefix,
)
from .coordinator import VidonCoordinator

# Platforms whose entities use a semantic suffix, e.g. button.<prefix>_home.
_SUFFIXED_PLATFORMS = ("button", "select", "sensor")
# Main entities inherit the bare prefix, e.g. remote.<prefix>.
_MAIN_PLATFORMS = frozenset({"remote", "media_player", "notify"})


def _entity_id(key: str, prefix: str) -> str:
    """Build a stable, human-readable entity id from the internal key.

    HA accepts an entity_id set by the integration as a suggestion; when the
    id is valid, the entity registry uses it verbatim instead of deriving one
    from the (possibly Chinese) device name. That keeps ids short, stable and
    identical to the ones documented in the Lovelace example.
    """
    if key in _MAIN_PLATFORMS:
        return f"{key}.{prefix}"
    for platform in _SUFFIXED_PLATFORMS:
        if key.startswith(f"{platform}_"):
            return f"{platform}.{prefix}_{key[len(platform) + 1:]}"
    return f"{DOMAIN}.{prefix}_{key}"


class VidonEntity(CoordinatorEntity[VidonCoordinator]):
    """Entity bound to one VIDON player device.

    ``unique_id`` is derived from the config entry id, never from the IP
    address, so changing the player's IP does not create a new device.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: VidonCoordinator,
        entry: ConfigEntry,
        key: str,
        *,
        translation_key: str | None = None,
        icon: str | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        prefix = normalize_entity_prefix(entry.data.get(CONF_ENTITY_PREFIX))
        # Main entities (remote / media_player) keep name=None so HA uses the
        # device name; secondary entities get a translated short name.
        if translation_key:
            self._attr_translation_key = translation_key
        if icon:
            self._attr_icon = icon
        self.entity_id = _entity_id(key, prefix)
        software = coordinator.data.software
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer=MANUFACTURER,
            name=entry.title,
            model=str(software.get("KIND") or "VIDON player"),
            sw_version=str(software.get("LAUNCHER") or software.get("SDK") or "") or None,
        )

    @property
    def available(self) -> bool:
        """Return False when the player is offline."""
        return super().available and self.coordinator.data.online
