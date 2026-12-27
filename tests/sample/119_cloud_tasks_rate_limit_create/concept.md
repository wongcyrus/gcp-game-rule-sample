# Controlling Throughput and Resilience with Google Cloud Tasks

## Why Rate-Limit Asynchronous Queues?
Asynchronous task queues decouple request intake from background execution, allowing web services to respond quickly while worker endpoints process jobs out of band. However, if a sudden burst of user activity enqueues thousands of tasks at once, an unconstrained queue will immediately forward that traffic spike to downstream databases, microservices, or third-party partner APIs—causing timeouts, HTTP `429 Too Many Requests` errors, or cascading outages.

**Google Cloud Tasks** protects downstream targets directly at the queue level by letting operators cap both dispatch velocity and in-flight parallelism without changing application code.

## Understanding Rate Limit Parameters
Cloud Tasks regulates queue throughput using a token-bucket model combined with an active concurrency ceiling:

- **Max dispatches per second**: The steady-state rate at which Cloud Tasks removes tasks from the queue and sends HTTP requests to your target handler. It acts like a speed limit on outgoing dispatches.
- **Max concurrent dispatches**: The maximum number of tasks that may be actively executing (awaiting an HTTP response from the worker) at the same instant. Even if the per-second rate allows more dispatches, Cloud Tasks pauses new dispatches whenever the active in-flight count reaches this ceiling.
- **Max burst size**: Automatically derived from the dispatch rate to absorb brief idle-to-active transitions smoothly.

Setting both parameters together is especially important when downstream handlers have variable latency: if a partner endpoint slows down from 100 ms to 2 seconds per request, **max concurrent dispatches** prevents hundreds of slow requests from piling up simultaneously.

## Exponential Backoff Retry Strategies
When a worker returns a non-2xx HTTP status code or times out, Cloud Tasks automatically retries the task according to the queue's **retry configuration**:

- **Max attempts**: Total delivery attempts before Cloud Tasks stops retrying and drops the task (including the initial attempt).
- **Min backoff**: The initial wait duration before the first retry after a failure.
- **Max doublings**: The number of times the retry delay doubles on consecutive failures (`min_backoff * 2^n`). After reaching `max_doublings`, subsequent intervals increase linearly rather than exponentially until reaching `max_backoff`.
- **Max backoff**: The upper bound on delay between any two retry attempts.

### Example Retry Progression
With `min_backoff = 2s`, `max_doublings = 3`, and `max_backoff = 60s`:
1. Attempt 1 fails -> wait `2s`
2. Attempt 2 fails -> wait `4s` (doubling #1)
3. Attempt 3 fails -> wait `8s` (doubling #2)
4. Attempt 4 fails -> wait `16s` (doubling #3)
5. Subsequent failures would advance linearly up to the `60s` cap until `max_attempts` is reached.

## Operational Best Practices
1. **Align Concurrency with Worker Capacity**: Size `max_concurrent_dispatches` below the connection pool or worker instance limit of your downstream target.
2. **Use Exponential Backoff to Avoid Thundering Herds**: Combining `min_backoff` with `max_doublings` spreads out retries so recovering services are not flooded again immediately.
3. **Make Task Handlers Idempotent**: Cloud Tasks guarantees *at-least-once* delivery, so handlers should safely tolerate occasional duplicate deliveries (for example, by tracking a task or request ID).
4. **Monitor Queue Depth and Attempt Metrics**: Track queue depth, oldest task age, and HTTP 429/5xx response rates in Cloud Monitoring to tune limits proactively.
