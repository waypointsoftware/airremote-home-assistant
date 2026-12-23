# Changelog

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
