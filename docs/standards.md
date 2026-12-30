# How PACE relates to established standards

PACE does not replace these standards, and following PACE is not evidence of compliance with them. This map helps a team find the matching PACE rules.

## OWASP API Security Top 10 (2023)

| Risk | PACE rules |
|---|---|
| API1 Broken Object Level Authorization | SEC-02, SEC-08, TEST-03 |
| API2 Broken Authentication | AUTH-01 to AUTH-07 |
| API3 Broken Object Property Level Authorization | SEC-07, API-01 |
| API4 Unrestricted Resource Consumption | SEC-01, API-04, PERF-01, RES-04 |
| API5 Broken Function Level Authorization | SEC-02, SEC-05, SEC-07 |
| API6 Unrestricted Access to Sensitive Business Flows | Partly: AUTH-05, PII-05 |
| API7 Server Side Request Forgery | SEC-06 |
| API8 Security Misconfiguration | OPS-06, OPS-07, FAIL-08 |
| API9 Improper Inventory Management | Partly: API-05 |
| API10 Unsafe Consumption of APIs | INT-01, INT-02, INT-04, SEC-01 |

API6 and API9 are only partly covered. Bot protection and an inventory of deployed APIs are outside this volume.

## Other references

| Reference | Where PACE uses it |
|---|---|
| [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | Use it for detailed, testable security requirements behind the SEC and AUTH rules |
| [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457), Problem Details for HTTP APIs | API-03, the default error format for new APIs |
| [OpenTelemetry](https://opentelemetry.io/) | OPS-04, trace propagation |
| [The Twelve-Factor App](https://12factor.net/) | OPS-06 and OPS-07 (configuration), RES-05 (disposability) |
| [Agent Skills](https://agentskills.io/specification) | The file format of the skill |
