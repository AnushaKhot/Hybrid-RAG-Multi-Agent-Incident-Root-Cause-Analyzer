# RB-302: HTTP 500 Due to Database Connection Pool Exhaustion

## Symptoms
- Spike in `HTTP 500 Internal Server Error` responses
- `HikariPool-1 - Connection is not available, request timed out` or `QueuePool limit reached`
- Elevated p99 API latency

## Root Cause
Long-running queries, missing indexes, or unclosed transactions exhausted the application's DB connection pool.

## Immediate Remediation
1. Kill long-running idle/blocking queries in the database.
2. Check recent deployments for N+1 queries or missing connection closures.
3. Scale connection pool size conservatively while keeping total connections below DB `max_connections`.
