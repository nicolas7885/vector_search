# Part 3 - MLOps / DevOps Reasoning

Answer briefly (max 5 lines per question)

## What would be your strategy to automate the deployment of this service on AWS?
I would not think about this as a single deployment. Each component can and should be deployed, or updated, on its own. Being retrocompatible with previous changes in order to facilitate rollbacks, canaries, etc. can help a lot with uptime. Deployment should be handled as part of a CI/CD pipeline, having built/compiled, build a docker image, upload it to the ecr, and deploying it (code deploy, or task definition update via terraform). An example of this would be github action with tagging or manual triggers using workkflows, running all previously mentioned tasks.

Notes:
- For infrastructure changes we could have terraform (in a separate repo for things not associated to a single service) which we should run the plan on the deployment pipeline, and after accepting it apply it. It is crucial that in this step no downtime generating changes are seen in the plan. This helps replicating infra in other envs, understanding infra, and simplifying its management longterm.
- We should set up a pipeline (github actions, jenkins, travis, circleCI) to build, lint, run static analysis, and test our code automatically and be requisites for merging to improve quality and reliability.

## How would you handle index updates (adding new embeddings) without downtime?
I’d choose a database and index that provides incremental updates with low latency, and/or with configurable tradeoffs. I would add a queue to handle persistence of requests and backpressure, batch updates, use asynchronous writes (if possible), rate limit, and even potentially delaying processing (like to lower traffic times) for index update.

## What key metrics would you monitor to ensure performance and availability?

- For services: Latency per endpoint and overall, cpu and memory per container and overall, apdex, health checks, error rate, throughput, requests per endpoint. Database pool metrics if present. Request tracing, and logs. A way to track and detect new errors (like datadog error tracking).
- For queues: time of oldest message in queue, available messages, avg life of msg in queue.
- For database: query latency, locks, cpu, sessions. Replica lag. For vectors, index update time, fragmentation, size.
- For caches: hit ratio, evictions, max size.
