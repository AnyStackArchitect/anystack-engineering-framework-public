# Production hardening checklist

- [ ] Production defaults are safe.
- [ ] Startup validates required config and fails non-zero on fatal error.
- [ ] Authentication and authorization are enforced server-side.
- [ ] Secrets are protected, masked, and replaceable.
- [ ] Network exposure is intentional and documented.
- [ ] Inputs, paths, headers, HTML, URLs, commands, and SQL are constrained.
- [ ] External calls have verification, size bounds, and timeouts.
- [ ] Transactions preserve atomic state.
- [ ] Concurrency/races have explicit tests.
- [ ] Missing/partial telemetry fails closed.
- [ ] Logs are useful, bounded, and sanitized.
- [ ] Static/browser behavior survives upgrades and failures.
- [ ] Material defects gained permanent regression tests.
