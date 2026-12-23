# Security

Report suspected vulnerabilities privately to support@airremote.io. Include the
integration version, Home Assistant version, and a description with credentials
and customer identifiers removed. Never attach your integration token or full
Home Assistant configuration. Do not disclose an unpatched vulnerability in a
public issue.

Each installation uses its own expiring, revocable selected-device token. The
public API validates current device and action access at queue time and dispatch.
A token grants no access beyond its selected devices and current account rights.
Use the smallest scope needed, and revoke a token if it may have been exposed.

This release supports cloud operation only. Protect Home Assistant itself and its
configuration/backup files, which contain the integration token.
