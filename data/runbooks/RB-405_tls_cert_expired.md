# RB-405: Upstream Service TLS Certificate Expiration

## Symptoms
- `x509: certificate has expired or is not yet valid`
- `SSLHandshakeException` between microservices
- Sudden 502/503 errors from API Gateway or ingress

## Root Cause
Automated certificate renewal (e.g., cert-manager) failed or the mounted TLS secret was not reloaded by the service.

## Immediate Remediation
1. Check certificate expiry with `openssl s_client -connect <host>:443`.
2. Trigger manual renewal via `cert-manager` or secrets manager.
3. Restart affected ingress/service pods to reload the updated certificate.
