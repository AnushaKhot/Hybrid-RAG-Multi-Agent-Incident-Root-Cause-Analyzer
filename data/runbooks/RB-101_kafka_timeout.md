# RB-101: Kafka Consumer Timeout & Rebalance Storm

## Symptoms
- `CommitFailedException` or `KafkaTimeoutError` in service logs
- Repeated consumer group rebalances
- Rising consumer lag on topic partitions

## Root Cause
Processing time per batch exceeds `max.poll.interval.ms`, causing the broker to evict the consumer and trigger a rebalance storm.

## Immediate Remediation
1. Increase `max.poll.interval.ms` or reduce `max.poll.records`.
2. Scale out the consumer group up to the topic partition count.
3. Offload slow downstream DB/HTTP calls to an async worker queue.
