# Database Choice: Azure Table Storage

## Selected Option: Azure Table Storage

## Evaluation Summary

| Option | Pros | Cons |
|---|---|---|
| **Azure Table Storage** | Simple key-value model, built into Storage Account (no extra cost), SDK bundled with `AzureWebJobsStorage`, low latency for simple lookups | No complex queries, no relations |
| Azure Cosmos DB | Global distribution, multiple APIs, rich query support | Overkill for simple log records; additional cost |
| Azure SQL Database | Full relational model, rich queries | Requires schema migrations, higher cost, heavier setup |
| Azure Blob Storage | Cheap, good for large objects | Not suited for structured record retrieval |

## Justification

The lab requires storing and retrieving text-analysis result records; a flat, schema-less workload with no relational joins or complex aggregations. Azure Table Storage is the natural fit:

1. **Already available**: the Function App's `AzureWebJobsStorage` connection string also grants access to Table Storage, so no additional resource needs to be provisioned.
2. **SDK simplicity**: the `azure-data-tables` package provides a clean Python client and works seamlessly with the Azurite emulator for local development.
3. **Cost**: Table Storage is billed per GB of data stored plus a tiny per-transaction fee; effectively free at lab scale.
4. **Sufficient query capability**: listing all records with `list_entities()` and sorting in Python covers the `GetAnalysisHistory` requirement completely.

## Schema

**Table name:** `analysishistory`

| Column | Type | Description |
|---|---|---|
| PartitionKey | String | Fixed value `"analysis"` |
| RowKey | String | UUID v4 — unique record ID |
| analyzedAt | String | ISO 8601 UTC timestamp |
| textPreview | String | First 200 characters of input text |
| wordCount | Int32 | |
| characterCount | Int32 | |
| characterCountNoSpaces | Int32 | |
| sentenceCount | Int32 | |
| paragraphCount | Int32 | |
| averageWordLength | Double | |
| longestWord | String | |
| readingTimeMinutes | Double | |
