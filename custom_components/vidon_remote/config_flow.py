"""Config flow, reconfigure flow and options for VIDON player."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import VidonClient, VidonCommandError, VidonConnectionError
from .const import (
    CMD_SOFTWARE_INFO,
    CONF_ENABLE_PUSH_EVENTS,
    CONF_ENTITY_PREFIX,
    CONF_HOST,
    CONF_NAME,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_TARGETS,
    CONF_TIMEOUT,
    DEFAULT_ENTITY_PREFIX,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TARGETS,
    DEFAULT_TIMEOUT,
    DOMAIN,
    RESP_SOFTWARE_INFO,
    normalize_entity_prefix,
)

_LOGGER = logging.getLogger(__name__)


def _suggest_prefix(hass: HomeAssistant) -> str:
    """Pick an unused entity-id prefix so several players stay distinguishable."""
    used = {
        normalize_entity_prefix(str(entry.data.get(CONF_ENTITY_PREFIX)))
        for entry in hass.config_entries.async_entries(DOMAIN)
    }
    candidate = DEFAULT_ENTITY_PREFIX
    number = 2
    while candidate in used:
        candidate = f"{DEFAULT_ENTITY_PREFIX}_{number}"
        number += 1
    return candidate


def _already_configured(
    hass: HomeAssistant, host: str, port: int, exclude_entry_id: str | None = None
) -> bool:
    """Return True if another config entry already points at this player."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        if exclude_entry_id and entry.entry_id == exclude_entry_id:
            continue
        if (
            str(entry.data.get(CONF_HOST, "")).strip() == host
            and int(entry.data.get(CONF_PORT, DEFAULT_PORT)) == port
        ):
            return True
    return False


def _connection_schema(
    host: str, port: int, name: str, prefix: str | None = None
) -> vol.Schema:
    """One form shared by the user and reconfigure steps.

    The entity prefix is only offered when adding a player: changing it later
    would break dashboards and automations, so reconfigure keeps it untouched.
    """
    schema: dict[Any, Any] = {
        vol.Optional(CONF_NAME, default=name): str,
        vol.Required(CONF_HOST, default=host): str,
        vol.Optional(CONF_PORT, default=port): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=65535)
        ),
    }
    if prefix is not None:
        schema[vol.Optional(CONF_ENTITY_PREFIX, default=prefix)] = str
    return vol.Schema(schema)


async def _test_connection(host: str, port: int) -> None:
    """Verify TCP connectivity before creating a config entry."""
    client = VidonClient(host, port)
    try:
        await client.async_connect()
        # A V8.1 player answers with SOFTWAREINFO. A missing answer is not
        # fatal (older firmware may stay silent), but a failed socket is.
        await client.async_send(
            CMD_SOFTWARE_INFO, expect=(RESP_SOFTWARE_INFO,), timeout=2.0
        )
    finally:
        await client.async_close()


class VidonConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for VIDON player."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add one player. Repeat this step for every player on the LAN."""
        errors: dict[str, str] = {}
        prefix_hint = _suggest_prefix(self.hass)
        if user_input is not None:
            host = str(user_input[CONF_HOST]).strip()
            port = int(user_input[CONF_PORT])
            name = str(user_input.get(CONF_NAME) or "").strip() or DEFAULT_NAME
            prefix = normalize_entity_prefix(user_input.get(CONF_ENTITY_PREFIX))
            if _already_configured(self.hass, host, port):
                return self.async_abort(reason="already_configured")
            try:
                await _test_connection(host, port)
            except (VidonConnectionError, VidonCommandError):
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001 - surface as unknown, never crash the flow
                _LOGGER.exception("Unexpected error while connecting to VIDON player")
                errors["base"] = "unknown"
            else:
                # The IP is deliberately kept out of entity ids and out of the
                # device title: a DHCP change must not rename every entity.
                return self.async_create_entry(
                    title=name,
                    data={
                        CONF_HOST: host,
                        CONF_PORT: port,
                        CONF_NAME: name,
                        CONF_ENTITY_PREFIX: prefix,
                    },
                )
        return self.async_show_form(
            step_id="user",
            data_schema=_connection_schema("", DEFAULT_PORT, DEFAULT_NAME, prefix_hint),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change host/port/name in place, keeping all entity ids stable."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            host = str(user_input[CONF_HOST]).strip()
            port = int(user_input[CONF_PORT])
            name = str(user_input.get(CONF_NAME) or "").strip() or DEFAULT_NAME
            if _already_configured(self.hass, host, port, entry.entry_id):
                return self.async_abort(reason="already_configured")
            try:
                await _test_connection(host, port)
            except (VidonConnectionError, VidonCommandError):
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error while reconfiguring VIDON player")
                errors["base"] = "unknown"
            else:
                self.hass.config_entries.async_update_entry(
                    entry,
                    title=name,
                    data={
                        **entry.data,
                        CONF_HOST: host,
                        CONF_PORT: port,
                        CONF_NAME: name,
                    },
                )
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reconfigure_successful")
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_connection_schema(
                str(entry.data.get(CONF_HOST, "")),
                int(entry.data.get(CONF_PORT, DEFAULT_PORT)),
                str(entry.data.get(CONF_NAME, DEFAULT_NAME)),
            ),
            errors=errors,
        )

    @staticmethod
    def async_get_options_flow(config_entry: object) -> VidonOptionsFlow:
        """Return the options flow handler."""
        return VidonOptionsFlow()


class VidonOptionsFlow(OptionsFlow):
    """Tune polling, push behaviour and the list of switchable players."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        options = self.config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                    ): vol.All(vol.Coerce(int), vol.Range(min=5, max=300)),
                    vol.Optional(
                        CONF_TIMEOUT,
                        default=options.get(CONF_TIMEOUT, DEFAULT_TIMEOUT),
                    ): vol.All(vol.Coerce(float), vol.Range(min=0.5, max=15)),
                    vol.Optional(
                        CONF_ENABLE_PUSH_EVENTS,
                        default=options.get(CONF_ENABLE_PUSH_EVENTS, True),
                    ): bool,
                    vol.Optional(
                        CONF_TARGETS,
                        default=options.get(CONF_TARGETS, DEFAULT_TARGETS),
                    ): TextSelector(
                        TextSelectorConfig(
                            type=TextSelectorType.TEXT,
                            multiline=True,
                        )
                    ),
                }
            ),
        )
