# Changelog

## 0.1.6 - 2026-12-23

- List all RUN-CHICKEN door models, explicitly including T50, T80, and Giant Edition.
- Keep the T80 physical-test note separate from the supported-model list.
- Documentation only; device controls and token scope are unchanged.

## 0.1.5 - 2026-12-23

- Make the AirRemote gateway hardware requirement explicit.
- Link to gateway purchasing and boat lift pre-order availability on airremote.io.
- Documentation only; device controls and token scope are unchanged.

## 0.1.4 - 2026-12-23

- Correct README text encoding in the Marketplace listing.
- Marketplace download and restart tested on Home Assistant 2026.12.3.
- Device controls and token scope are unchanged.

## 0.1.3 — 2026-12-23

Initial public package for Home Assistant 2026.12+.

- Scoped-token setup, reconfiguration, and reauthentication.
- Gateway connection and explicitly assumed last-command state.
- API-defined action buttons and bounded integer duration controls.
- T80-only 120-second queue window and extended result tracking.
- Business logo bundled with the integration.
- No automatic movement retries or credential logging.
- Installation documentation, contract tests, HACS and hassfest workflows.

Physical validation: RUN-CHICKEN T80 commands exercised locally. Extended queue
window and lift hardware need supervised field validation; no certification claimed.
