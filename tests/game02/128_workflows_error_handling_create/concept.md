# Concept Guide: Google Cloud Workflows HTTP Error Handling

## Why Error Handling Matters in Orchestration
Modern cloud applications frequently coordinate calls across multiple internal microservices and third-party HTTP APIs. Without explicit error handling, a single transient `503 Service Unavailable`, rate-limit `429 Too Many Requests`, or client `400 Bad Request` response immediately aborts the workflow execution. Google Cloud Workflows provides declarative `try` / `retry` / `except` constructs so workflows can distinguish recoverable transient faults from permanent failures and return predictable payloads to callers.

## How `http.get` Exceptions Work in Cloud Workflows
By default, standard library HTTP connectors (`http.get`, `http.post`, `http.request`) succeed on `2xx` responses and automatically raise an `HttpError` exception for non-2xx status codes or network timeouts. An `HttpError` map exposes useful diagnostic properties:
- `code`: The integer HTTP status code (for example, `400`, `404`, or `503`).
- `message`: A descriptive error message from the HTTP runtime.
- `body` and `headers`: Response metadata when returned by the remote server.

## Declarative `try` / `retry` / `except` Blocks
Within a workflow step, `try`, `retry`, and `except` work together in sequence:

1. **`try`**: Executes a list of `steps` (such as calling `http.get` and returning a success payload).
2. **`retry`**: Evaluated first whenever a step inside `try` raises an exception.
   - `predicate`: A boolean expression or built-in predicate such as `${http.default_retry_predicate}`, which retries connection errors and HTTP `429`, `502`, `503`, and `504` responses while immediately skipping retries for permanent client errors like `400` or `404`.
   - `max_retries`: Maximum number of retry attempts after the initial call.
   - `backoff`: Controls exponential delay growth using `initial_delay`, `max_delay`, and `multiplier`.
3. **`except`**: Runs if no retry predicate matches or all `max_retries` are exhausted. Binding the caught exception with `as: e` lets the workflow inspect `e`, log or transform the failure, and return a structured fallback JSON object so downstream systems receive a clean error contract rather than an unhandled crash.
