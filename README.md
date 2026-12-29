# VIDON Remote for Home Assistant

Home Assistant custom integration for controlling VIDON players over the local network. It provides a config flow, media player entities, remote buttons, selectors, sensors, notification support, diagnostics, and a Lovelace remote-control card.

## Features

- Local TCP control of VIDON players
- UI setup and reconfiguration from **Settings > Devices & services**
- Media player, remote, button, select, notify, and sensor entities
- Multiple players with stable entity prefixes
- Optional push events for 2.4G remote shortcut keys
- Lovelace card for remote control

## Requirements

- Home Assistant 2024.6 or newer
- A VIDON player reachable from Home Assistant over the LAN
- The player's network control service enabled
- TCP control port, usually `33080`

## Installation

Install **VIDON Remote** from Home Assistant Marketplace (called HACS on Home Assistant 2026.10 and older), or add this repository as a custom repository while it is being reviewed for the default catalog.

After installation, restart Home Assistant if prompted. Then open **Settings > Devices & services > Add integration** and search for **VIDON player**.

Enter:

- Device name
- Player IP address or hostname
- TCP control port
- A unique lowercase entity prefix for each player

## Lovelace card

The integration includes `www/vidon_remote/vidon-remote-card.js`.

Add the JavaScript module as a dashboard resource using the path provided by the Marketplace/HACS installation, then add a manual card:

```yaml
type: custom:vidon-remote-card
name: VIDON player
entity_prefix: vidon_player
```

Use the entity prefix selected during integration setup. If more than one player is configured, each player must use a different prefix.

## Options and services

Open the integration options to configure status polling, command timeout, remote shortcut events, and additional switchable targets.

The integration also exposes the `vidon_remote.set_target` service for switching a configured entry to another LAN player without changing entity IDs.

## Troubleshooting

- Confirm Home Assistant can reach the player IP and TCP port.
- Confirm network control is enabled on the player.
- Check the Home Assistant log for connection or command errors.
- Do not use the same entity prefix for multiple players.
- If a player changes IP, use the integration's **Reconfigure** action.

## Removal

Remove the integration from **Settings > Devices & services**, then remove the repository from Marketplace/HACS if it was installed there. The Lovelace card resource can be removed from **Settings > Dashboards > Resources**.

## Support

Please report bugs and feature requests in the GitHub Issues page for this repository.

## License

MIT License. See `LICENSE`.
