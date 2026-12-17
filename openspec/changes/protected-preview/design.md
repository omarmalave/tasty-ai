## Decisions

Use a separate entry point behind Render TLS. Require a strong random secret before binding, compare Basic credentials in constant time and check the configured hostname and POST origin. Expose only a minimal health response anonymously. Disable model routes on the ephemeral host regardless of key presence. Build derived indexes from the pinned CSV in temporary storage. Do not use the preview handler for general production traffic.
