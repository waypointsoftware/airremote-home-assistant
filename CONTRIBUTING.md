# Contributing

Open an issue before a substantial change. Include version numbers and sanitized
steps to reproduce. Never include tokens, full configuration files, or customer data.

## Tests

With Python and the supported Home Assistant dependencies installed:

```sh
PYTHONPATH=. python -m unittest discover -s tests -v
```

The CI workflow uses the official Home Assistant 2026.12.3 container. Tests mock
HTTP and device actions and never operate equipment. HACS validation and hassfest
must also pass without ignored checks.

## Release

1. Run all checks and review the packaged file list.
2. Update manifest version and changelog together.
3. Make a full GitHub release with the matching version tag (not just a tag).
4. Verify custom-repository installation on a fresh Home Assistant instance.
5. Supervise hardware movement tests and report exactly what was tested.

The repository root contains one integration under custom_components/airremote.
Do not add configuration, secrets, logs, firmware, or application/backend source.
