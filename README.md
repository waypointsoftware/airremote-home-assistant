# AirRemote for Home Assistant

<img src="custom_components/airremote/brand/icon.png" alt="AirRemote" width="128">

Control compatible chicken doors and boat lifts through your AirRemote gateway,
and use their cloud status in Home Assistant dashboards and automations.

[AirRemote website](https://airremote.io/home-assistant) |
[API reference](https://airremote.io/docs/home-assistant-api) |
[Report an issue](https://github.com/waypointsoftware/airremote-home-assistant/issues)

[![Validation](https://github.com/waypointsoftware/airremote-home-assistant/actions/workflows/validate.yaml/badge.svg)](https://github.com/waypointsoftware/airremote-home-assistant/actions/workflows/validate.yaml)

## Requirements

- Home Assistant 2026.12 or later. Tested with Home Assistant Container 2026.12.3.
- An **AirRemote gateway** for your compatible device. Purchase the chicken door
  gateway from the [AirRemote website](https://airremote.io/pricing). For boat lift
  gateway availability, see [boat lift pre-orders](https://airremote.io/boat-lift-preorder).
- An AirRemote account, with your gateway provisioned and a compatible device
  already working in the AirRemote app.
- Internet access from both Home Assistant and the gateway. This is cloud polling,
  not a direct Bluetooth connection from Home Assistant.

## Install

<!-- HACS:START -->
[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=waypointsoftware&repository=airremote-home-assistant&category=integration)

Until this integration is accepted into the public catalog, use the button above,
or add `https://github.com/waypointsoftware/airremote-home-assistant` as a custom
repository in **Settings > Marketplace**, category **Integration**. Install
**AirRemote**, then restart Home Assistant when prompted.

For manual installation, copy `custom_components/airremote` from a release into
`<config>/custom_components/airremote` and restart Home Assistant.
<!-- HACS:END -->

## Connect your devices

1. In [AirRemote Settings](https://airremote.io/settings), find **Home Assistant
   integrations**, name a token, select only the devices you want, and choose an
   expiration. Enable control only if you want Home Assistant to operate them.
2. Copy the token when it is displayed. It is shown only once.
3. In Home Assistant, open **Settings > Devices & services > Add integration**,
   search for **AirRemote**, and enter the token.
4. Assign the imported devices to an area.

[Start AirRemote setup](https://my.home-assistant.io/redirect/config_flow_start/?domain=airremote)

Read-only tokens add status sensors. Control tokens also add the actions your
account is currently allowed to perform. No AirRemote account password is needed.
The token is stored in Home Assistant's config entry; protect your Home Assistant
configuration and backups like credentials. It is never exposed in entity attributes.

To replace the token or change device/control scope, open the AirRemote integration
entry's menu and choose **Reconfigure**. Create the replacement token in AirRemote,
then enter it here. Revoke the old token after verifying the replacement works.
Expired or revoked tokens trigger reauthentication. Removing the integration from
Home Assistant does not revoke its token: revoke it separately in AirRemote Settings.

## Entities

| Entity | Meaning |
| --- | --- |
| Gateway connection | Whether the AirRemote API reports a fresh, online gateway connection. |
| Last command state | State inferred from the last successful command, **not measured physical position**. |
| Action buttons | Currently permitted actions and labels from the device's API action definitions. |
| Duration controls | Whole-second arguments within the device's current minimum and maximum. |

Status polls every 30 seconds. A lost share or unavailable gateway makes the
corresponding device unavailable. Permission checks also occur on the server when
commands are queued and dispatched. New devices or newly granted actions require
reloading the integration; removed permissions make existing controls unavailable.
Duration values reset to their minimum after a reload/restart and are clamped if
the server's limits change.

## Supported devices and limitations

- **RUN-CHICKEN doors - all models, including T50, T80, and Giant Edition:** Open/Close buttons,
  gateway connection, and last command state through your AirRemote gateway.
  Physical testing so far used a T80. Close was verified through Home Assistant;
  Open was verified through the
  AirRemote app. The initial Home Assistant Open expired in the queue; the T80 queue now allows 120 seconds and tracks results for up to
  164 seconds. The updated queued-command case still needs a supervised field retest.
- **GEM / Hi-Tide boat lifts:** API-defined actions and bounded duration arguments
  are supported by the client. They have **not been physically tested through this
  integration**. Only use actions exposed by your provisioned AirRemote device.

There is no measured position, movement percentage, obstruction detection,
local/offline operation, or claim of Works with Home Assistant certification.
This is a custom integration maintained by Waypoint Software.

Each button press sends one request with its own idempotency key. It is never
silently resent after a network failure. Commands for devices other than T80 have
a 30-second queue lifetime and are tracked for 20 seconds. A pending/sent result
is not proof of physical movement. Inspect AirRemote command history before retrying
an uncertain outcome. A button's `Unknown` state means it has not been pressed yet;
it does not describe the door or lift position.

## Automation example

With a read-only token, notify when the gateway goes offline:

```yaml
alias: AirRemote gateway offline
triggers:
  - trigger: state
    entity_id: binary_sensor.coop_door_gateway_connection
    to: "off"
    for: "00:02:00"
actions:
  - action: persistent_notification.create
    data:
      title: AirRemote
      message: The Coop Door gateway is offline. Check power and Wi-Fi.
```

Replace the entity ID with the actual ID from your installation. Use supervised
button presses for initial movement tests. Keep the doorway clear and follow the
equipment manufacturer's rules. A cloud automation must not replace lift controls,
emergency stops, or required supervision.

## Troubleshooting

- **AirRemote is not in Add integration:** install it first and restart Home Assistant.
- **Invalid token:** check its expiration/revocation and create a replacement if needed.
- **No action buttons:** the token is read-only or your account lacks those actions.
- **Canceled command:** inspect AirRemote command history. An expired queue window,
  revoked token, or changed device access can cancel commands before dispatch.
- **Unavailable:** check gateway power/Wi-Fi and device access in the AirRemote app.
- **Outcome cannot be confirmed:** inspect command history before pressing again.

## Updates, removal, and development

Install releases through the Marketplace and restart when prompted. To uninstall,
remove the AirRemote config entry under Devices & services, then uninstall the
repository in the Marketplace and restart. Revoke the AirRemote token separately.

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and release checks, and
[CHANGELOG.md](CHANGELOG.md) for changes. Report vulnerabilities privately as
explained in [SECURITY.md](SECURITY.md). Do not post tokens, account details,
Home Assistant configuration, or customer screenshots in public issues.

The code is MIT licensed. The AirRemote name and business logo remain Waypoint
Software's brand assets; the license does not grant trademark rights.
