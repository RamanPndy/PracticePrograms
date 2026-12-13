# **System Design: Keyword Frequency Counter Across 1 Billion Files**

This is a large-scale distributed data processing problem. The goal is to process **1 billion files**, identify a predefined set of keywords (for example, `error`, `warning`, `exception`, `timeout`), and maintain the count of each keyword in every file.

For example, given:

```
file-001.log:
error: connection failed
warning: retrying
error: timeout
```

Expected output:

```
{
  "file_id": "file-001",
  "keyword_counts": {
    "error": 2,
    "warning": 1,
    "exception": 0,
    "timeout": 1
  }
}
```

I'll approach this as a senior backend / distributed systems interview: requirements, architecture, data model, processing pipeline, scaling, failure handling, and trade-offs.

## **1. Clarify requirements**

First, establish assumptions with the interviewer.

| Requirement     | Assumption                       |
| --------------- | -------------------------------- |
| Number of files | 1 billion                        |
| File types      | Text files / logs                |
| Keywords        | Predefined dictionary            |
| Output          | Count of every keyword per file  |
| Processing      | Distributed and parallel         |
| Result          | Persisted and queryable          |
| File updates    | Files can be added or modified   |
| Counting        | Exact, case-insensitive matching |
| File size       | Variable, potentially large      |

Important clarification: Do we need to count keywords only as complete words, or should `error` also match `errors` and `terror`?

For this design, assume case-insensitive whole-word matching.

## **2. High-level architecture**

The most important design decision is to **avoid processing 1 billion files sequentially on one machine**.

Use distributed workers to process files in parallel.

[Designing a Distributed Log Processing System at Scale](https://images.openai.com/static-rsc-4/-IOuXz_yz6tk7NVBdS2jkcARgCf22zedhvTuWgkbcFGwS2kbgqcvKyy3xc7KrfEcx3M7sulxse0eQTP2R8QjIbh3JqXknXLA09nhXLrFKYFGmfmlb1ctMYwvodtJuJLeIkor59XYOIPfWTrocp2HqXAeiT2sY3iFQp3Sdt5CQhE?purpose=inline)
https://images.openai.com/static-rsc-4/-IOuXz_yz6tk7NVBdS2jkcARgCf22zedhvTuWgkbcFGwS2kbgqcvKyy3xc7KrfEcx3M7sulxse0eQTP2R8QjIbh3JqXknXLA09nhXLrFKYFGmfmlb1ctMYwvodtJuJLeIkor59XYOIPfWTrocp2HqXAeiT2sY3iFQp3Sdt5CQhE?purpose=inline

[sdcourse.substack.com](https://sdcourse.substack.com/p/distributed-log-processing-system?utm_source=chatgpt.com)

**1. File Storage**

S3 / HDFS / distributed object storage

**2. File Discovery / Scanner**

Enumerates files and generates processing jobs

**3. Job Queue**

Kafka / distributed task queue

**4. Distributed Processing Workers**

Worker 1

Worker 2

Worker 3

Worker 4

Worker 5

Worker N

Fetch file → scan keywords → calculate counts

**5. Results Storage**

Distributed database / analytical storage

**6. Query API**

Get keyword counts for a given file

## **3. File processing algorithm**

Each worker receives a file-processing job.

A naive implementation would search the file separately for every keyword.

For example, if there are 100 keywords, that means scanning the file 100 times.

Instead, we should scan the file once and identify all keywords simultaneously.

### **Approach A: Hash map / single-pass scanning**

For a small number of keywords, use a hash set for lookup.

```
from collections import Counterimport rekeywords = {    "error",    "warning",    "exception",    "timeout"}def count_keywords(file_path):    counts = Counter({k: 0 for k in keywords})    with open(file_path, "r", encoding="utf-8") as f:        for line in f:            words = re.findall(r"\b\w+\b", line.lower())            for word in words:                if word in keywords:                    counts[word] += 1    return dict(counts)
```

Complexity:

- Let N = number of words in the file.
- Let K = number of predefined keywords.
- Hash lookup takes approximately O(1) average time.

Overall time complexity:

\\[ O(N) \\]

This is much better than scanning the file separately for every keyword, which costs approximately O(K × N).

### **Approach B: Trie / Aho-Corasick algorithm**

Now suppose we have 100,000 predefined keywords.

A hash set still works for whole-word matching, but if keywords are phrases or substring patterns, repeatedly testing every token or pattern becomes expensive.

Use the **Aho-Corasick algorithm**.

[String Matching Algorithms](https://images.openai.com/static-rsc-4/esA-b5fC7P0bnEJA1KxiAhl3MU23W6B6t3mUwTZ7x68CwvSjpOjG04zkTDPx9dYe9zL0SaLHwSVWnCxOgifJsn3OvIb3mo9Ayov2dllUmWA0vJu3g9kAYoIdE55tiqpBBlfZjoBAj9NSpXINFU37uUgkO6yS7ADp-FiGgFYHoJg?purpose=inline)

[logicae.kr](https://www.logicae.kr/string-matching-algorithms/?utm_source=chatgpt.com)

It builds a finite-state matching automaton from all keywords.

Example dictionary:

```
error
warning
connection timeout
database error
```

The algorithm:

1. Builds a trie from all keywords.
2. Adds failure links.
3. Processes the file in one pass.
4. Identifies all matching patterns.
5. Increments the corresponding counters.

Complexity:

\\[ O(N + Z) \\]

Where:

- N = total characters in the file.
- Z = number of matches found.

The automaton construction also has a cost proportional to the total keyword length.

**Interview recommendation:** Use a hash set for a small dictionary of complete words. Use Aho-Corasick for a large dictionary of arbitrary strings or phrases.

## **4. How do we distribute 1 billion files?**

We should not create one Kafka message per file without considering the overhead. Instead, use a discovery service that creates batches of file-processing jobs.

For example:

```
{
  "batch_id": "batch-1001",
  "files": [
    {"file_id": "f1", "storage_path": "s3://bucket/f1"},
    {"file_id": "f2", "storage_path": "s3://bucket/f2"},
    {"file_id": "f3", "storage_path": "s3://bucket/f3"}
  ]
}
```

There are two possible approaches:

| Approach                 | Advantages                                 | Disadvantages                         |
| ------------------------ | ------------------------------------------ | ------------------------------------- |
| One message per file     | Simple retries and tracking                | Huge number of messages               |
| Batch of file references | Lower queue overhead, efficient scheduling | More complex partial failure handling |

I'd choose **batches of file references**, with a bounded batch size. For example, 100–1,000 files per job, adjusted according to file sizes.

Do not put file contents into Kafka. Send file IDs, storage paths, versions and processing metadata. Workers fetch the actual contents from storage.

### **Partitioning strategy**

Partition jobs using a stable hash of `file_id`:

```
partition = hash(file_id) % number_of_partitions
```

This distributes jobs across Kafka partitions.

However, there is an important distinction:

- Kafka partitioning distributes jobs.
- Worker scheduling distributes actual processing.
- File sizes can vary significantly, so equal numbers of files do not necessarily mean equal workloads.

Use file-size-aware batching or dynamically assigned work to avoid a few workers getting stuck with very large files.

## **5. Database schema design**

We need to store the keyword counts for every file.

There are two reasonable approaches.

### **Option A: One row per file, JSON counts**

```
CREATE TABLE file_keyword_counts (
    file_id       VARCHAR(100) PRIMARY KEY,
    file_version  VARCHAR(100),
    status        VARCHAR(20),
    keyword_counts JSONB,
    processed_at  TIMESTAMP
);
```

Example record:

```
{
  "file_id": "file-001",
  "file_version": "v1",
  "status": "COMPLETED",
  "keyword_counts": {
    "error": 10,
    "warning": 5,
    "timeout": 2
  }
}
```

Advantages:

- Simple schema.
- Easy to retrieve all counts for a file.
- No schema migration when adding a keyword.

Disadvantages:

- Harder to aggregate individual keywords efficiently at large scale.
- Large JSON documents can become expensive to update and index.

### **Option B: One row per file and keyword**

```
CREATE TABLE file_keyword_counts (
    file_id       VARCHAR(100),
    file_version  VARCHAR(100),
    keyword       VARCHAR(100),
    count         BIGINT,
    processed_at  TIMESTAMP,
    PRIMARY KEY (file_id, file_version, keyword)
);
```

Example:

| file_id  | keyword | count |
| -------- | ------- | ----- |
| file-001 | error   | 10    |
| file-001 | warning | 5     |
| file-001 | timeout | 2     |
| file-002 | error   | 7     |
| file-002 | warning | 3     |

Advantages:

- Efficient keyword-specific queries.
- Easy to aggregate counts across files.
- Better suited to relational analytics.

Disadvantages:

- More rows.
- More storage and index overhead.

**My choice:** If the primary query is "show all keyword counts for a file", use a JSON/document representation. If the primary requirement includes analytics such as "find files with more than 100 errors", use a columnar analytical store or a normalized schema with suitable indexing.

At billion-file scale, I would generally separate the operational metadata store from the analytical query store.

## **6. API design**

The API should support fetching counts for a single file, multiple files, and optionally searching by keyword.

**Get counts for a file**

```
GET /v1/files/{file_id}/keyword-counts
```

Response:

```
{
  "file_id": "file-001",
  "status": "COMPLETED",
  "counts": {
    "error": 10,
    "warning": 5,
    "timeout": 2
  }
}
```

**Get counts for multiple files**

```
POST /v1/files/keyword-counts/query
```

Request:

```
{
  "file_ids": ["file-001", "file-002"]
}
```

**Find files containing a keyword above a threshold**

```
GET /v1/search?keyword=error&min_count=100
```

This last query is a different access pattern. It should be backed by a suitable secondary index or analytical store, rather than scanning all one billion file records.

## **7. Handling file updates and duplicate processing**

This is one of the most important parts of the design.

Suppose a file is processed and has:

```
{
  "error": 10,
  "warning": 5
}
```

Later, the file is modified and the new counts are:

```
{
  "error": 15,
  "warning": 3
}
```

We must replace the old result, not add the new counts to it.

### **Use file versioning**

Maintain metadata such as:

```
file_id
file_version
content_checksum
processing_status
processed_at
```

The worker should:

1. Fetch the file.
2. Calculate its checksum or obtain its storage version.
3. Check whether this version has already been processed.
4. Calculate keyword counts.
5. Write the complete result for that version.
6. Mark the version as completed.

Use an atomic upsert or version-checked transaction when updating the result.

For example:

```
INSERT INTO file_keyword_counts (
    file_id, file_version, keyword_counts, status
)
VALUES (
    'file-001', 'v2',
    '{"error": 15, "warning": 3}',
    'COMPLETED'
)
ON CONFLICT (file_id)
DO UPDATE SET
    file_version = EXCLUDED.file_version,
    keyword_counts = EXCLUDED.keyword_counts,
    status = EXCLUDED.status
WHERE file_keyword_counts.file_version < EXCLUDED.file_version;
```

This is illustrative SQL; production version comparisons should use a monotonic version or explicit generation number, not arbitrary version strings.

### **What if a worker crashes?**

Consider this flow:

```
Worker receives job
       |
       v
Reads file and calculates counts
       |
       v
Writes result to database
       |
       X Worker crashes before acknowledging job
       |
       v
Job is delivered again
```

The job can be processed more than once.

Solution:

- Make processing idempotent.
- Identify work by `(file_id, file_version)`.
- Write results using an atomic upsert.
- Acknowledge the job only after the result is durable.

This gives us at-least-once job delivery with idempotent result writes.

## **8. How do we handle very large files?**

A single file could be several GB. We should avoid loading the entire file into memory.

Use streaming:

```
def process_file(file_path, keywords):    counts = {keyword: 0 for keyword in keywords}    with open(file_path, "r", encoding="utf-8") as f:        for line in f:            process_line(line, counts, keywords)    return counts
```

For a very large file, we can split it into chunks and process them in parallel.

**Large file processing**

**File: 10 GB**

**Chunk 1**

Independent scan

**Chunk 2**

Independent scan

**Chunk 3**

Independent scan

**Chunk 4**

Independent scan

**Merge partial counts**

**Final file-level counts**

For chunk processing, be careful with keyword boundaries.

Example: A chunk ends with:

```
conn
```

The next chunk begins with:

```
ection error
```

If `connection` is a keyword, scanning chunks independently would miss it.

Solutions:

- Add an overlap of up to `maximum_keyword_length - 1` characters.
- Count only matches whose starting position belongs to the current chunk.
- Alternatively, carry matcher state across chunk boundaries.

For Aho-Corasick, matcher state can also be carried between sequential chunks.

## **9. Capacity estimation and scalability**

An interviewer will likely ask: How much infrastructure do you need?

Let's make explicit assumptions.

- Number of files: 1 billion.
- Average file size: 1 MB.
- Total data: approximately 1 PB.
- Target processing time: 24 hours.

Required throughput:

\\[ \frac{1,000,000,000}{86,400} \approx 11,574 \text{ files/sec} \\]

Required aggregate read throughput:

\\[ \frac{1 \text{ PB}}{86,400} \approx 11.6 \text{ GB/sec} \\]

This is a substantial distributed processing workload.

Suppose a benchmark shows each worker can process 50 MB/sec.

\\[ \frac{11.6 \text{ GB/sec}}{50 \text{ MB/sec}} \approx 232 \text{ workers} \\]

In practice, provision more capacity for:

- Storage throughput limits.
- Network bandwidth.
- Uneven file sizes.
- Worker failures.
- Queue overhead.
- Database write throughput.
- Retries and operational headroom.

These are illustrative estimates, not a production sizing recommendation. Benchmark the complete pipeline, not just the keyword matching function.

## **10. Failure handling and observability**

| Failure                         | Solution                        |
| ------------------------------- | ------------------------------- |
| Worker crashes                  | Retry job                       |
| Duplicate job                   | Idempotent result writes        |
| File unavailable                | Bounded retry and error status  |
| Corrupt file                    | Mark failed, send to DLQ        |
| Storage throttling              | Backoff and concurrency limits  |
| Database unavailable            | Buffer/retry results            |
| Worker overload                 | Bounded queues and backpressure |
| File modified during processing | Version/checksum validation     |
| Partial chunk failure           | Retry individual chunks         |

Monitor:

- Files processed per second.
- Bytes processed per second.
- Queue lag.
- Processing latency (p50/p95/p99).
- Failed and retried jobs.
- Worker CPU and memory.
- Storage read throughput.
- Database write latency.
- Percentage of files completed.

## **11. Batch processing vs streaming processing**

There are two possible requirements, and they lead to different architectures.

| Aspect     | Batch processing            | Streaming processing         |
| ---------- | --------------------------- | ---------------------------- |
| Input      | Existing 1 billion files    | Newly created/modified files |
| Trigger    | Scheduled job               | File creation/update event   |
| Processing | Spark / distributed workers | Kafka + worker consumers     |
| Latency    | Minutes to hours            | Seconds to minutes           |
| Best for   | Initial historical scan     | Continuous updates           |

**My recommendation: Hybrid architecture.**

1. Use distributed batch processing (e.g. Apache Spark) for the initial 1-billion-file scan.
2. Use storage events or a change-data/event pipeline to detect new and modified files.
3. Publish those events to Kafka.
4. Use Kafka consumers for incremental processing.
5. Store results in the same result store, keyed by file ID and version.

This avoids repeatedly scanning all one billion files.

## **12. Final architecture I'd propose in an interview**

## **Hybrid keyword processing system**

**Object Storage**

1 billion files

**Initial scan**

Batch discovery

**Spark**

Historical processing

**File change events**

Incremental updates

**Kafka**

Event processing

**Distributed keyword workers**

Streaming reads + Aho-Corasick / hash matching

**Versioned result storage**

Idempotent writes + file-level counts

**Query API**

Counts per file / keyword-based search