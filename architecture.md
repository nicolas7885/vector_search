# Architecture diagram

![Architecture Diagram](./architecture.drawio.png)

## Components

- ECS clusters: Easy to set up with automatic horizontal scaling. Can scale vertically.
- Admin API. Handles product changes, admin access control, configurations. Could potentially have a callback for embedding generated, and take the responsibility of updating metadata, decoupling embedding generator from it.
- Search API. Receives user queries, requests embedding generator. If user requests have locality, it could communicate with a redis cache to avoid reprocessing, but one should be careful about cache sizes and eviction policies if ttl is high.
- Embedding generator: consumes product updates, generates embeddings for them, and for search data. After consuming product updates, inserts new vector, and updates metadata, linking it to its new vector. Recommended separation (like through an Application load balancer path rules) of ingestion consumers and user search tasks. An ingestion bottleneck should not affect search.
- Databases:
  - Metadata DB. Relational database handling non vector data of products and rules. Recommended scaling horizontally with master slave, at the same time granting failover capabilities. Can also scale vertically, improve indexes, and fix bad queries. Automatic snapshots for reliability. I have a bias for Postgresql, from usage, and i recommend it.
  - Vector DB. Vector database. Should support Approximate Nearest Neighbour indexes (e.g., HNSW), so that we can incrementally update them. Scales horizontally with sharding/partitioning. I don't have enough hands-on experience to recommend a specific implementation.
- Ingestion pipeline: either an sqs queue or a kafka to process data. This can have backpressure, guaranteeing we will eventually process all new products, losing nothing if a single consumer goes down.
- Images: A data store (s3). A cdn to provide access to images if necessary. The data store avoids having to pass the image bytes through each request.
- Monitoring: Recommended sidecar to extract service metrics, and send them to processing location, be it datadog, or some other solution. Agents (like OTel Collector) can be configured to send database monitoring data to processing location. There are sdk for most languages to expose tracing and general metrics as well. With those metrics, monitors and alarms can be setup. Examples are application apdex, cpu, memory, database slowest queries, long running queries, connection pools, error rates, latency, etc.

## Performance and scaling

In order to maintain a low latency, we will need to set up proper autoscaling, using existing metrics of current service nodes vs traffic as a starting point, and allowing for considerable resource usage increase. As we increase traffic, we will have to tackle bottlenecks, fine tune autoscaling strategies, and continue to grow. We might have to add more database replicas if we have increased read traffic, partition the vector database if individual searches are too slow, or if the indexes have gotten too large/slow.

As long as each individual search takes less than 200ms in the embedding generator, we could get up to 200ms in vector search, 50ms enriching with metadata, and 50ms for extra processing. Consumer speed should be balanced to not overload the database, impacting search performance.
