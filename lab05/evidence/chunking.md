# Chunking Tuning

The 500-character chunks with 100-character overlap gave relevant Saturday
laboratory evidence in the top three results. The overlap kept the laboratory
hours together with the surrounding opening-hours section.

| Chunk size | Overlap | Chunks | Effect |
|---|---|---|---|
| 250 | 100 | 34 | More precise retrieval, but related facts may be split across more chunks. |
| 500 | 100 | 14 | Best balance for these short clinic documents. |
| 1,000 | 100 | 8 | Fewer chunks, but more unrelated text can dilute relevance. |

The tuning values are derived from the actual document lengths and the same
split function. Re-ingest with `python lab05/ingest.py --size 250 --overlap 100`
and `python lab05/ingest.py --size 1000 --overlap 100` to reproduce each run.
