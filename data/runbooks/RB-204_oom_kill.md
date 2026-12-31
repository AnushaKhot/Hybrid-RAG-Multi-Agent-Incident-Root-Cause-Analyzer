# RB-204: Kubernetes OOMKilled (Exit Code 137)

## Symptoms
- Pod terminated with `OOMKilled` and Exit Code `137`
- Memory usage spikes right up to `resources.limits.memory`
- Frequent `CrashLoopBackOff` restarts

## Root Cause
The container exceeded its cgroup memory limit due to an undersized limit, unbounded in-memory cache, or JVM heap (`-Xmx`) exceeding container capacity.

## Immediate Remediation
1. Inspect heap dump / memory profile for leaks or unbounded caches.
2. Set JVM `-Xmx` to 70-75% of container memory limit.
3. Temporarily increase `resources.limits.memory` and redeploy.
