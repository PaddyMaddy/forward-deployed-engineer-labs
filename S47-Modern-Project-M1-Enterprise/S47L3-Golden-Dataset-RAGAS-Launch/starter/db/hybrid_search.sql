-- Hybrid search: vector (cosine) + full-text, fused with Reciprocal Rank Fusion (k = 60).
-- The ACL filter is inside BOTH candidate lists, so nothing outside the user's tenant and groups is ever ranked.
WITH vec AS (
    SELECT id, row_number() OVER (ORDER BY embedding <=> %(q)s) AS r, 1 - (embedding <=> %(q)s) AS similarity
    FROM chunks
    WHERE tenant = %(tenant)s AND groups && %(groups)s::text[]
      AND (%(docs)s::text[] IS NULL OR doc_id = ANY(%(docs)s::text[]))
    ORDER BY embedding <=> %(q)s
    LIMIT %(candidates)s
), kw AS (
    SELECT id, row_number() OVER (ORDER BY ts_rank_cd(tsv, query) DESC) AS r
    FROM chunks, websearch_to_tsquery('english', %(text)s) AS query
    WHERE tenant = %(tenant)s AND groups && %(groups)s::text[] AND tsv @@ query
      AND (%(docs)s::text[] IS NULL OR doc_id = ANY(%(docs)s::text[]))
    ORDER BY ts_rank_cd(tsv, query) DESC
    LIMIT %(candidates)s
)
SELECT c.id, c.doc_id, c.title, c.heading, c.text, coalesce(vec.similarity, 0) AS similarity,
       coalesce(1.0 / (60 + vec.r), 0) + coalesce(1.0 / (60 + kw.r), 0) AS score
FROM chunks c
LEFT JOIN vec ON vec.id = c.id
LEFT JOIN kw  ON kw.id  = c.id
WHERE vec.id IS NOT NULL OR kw.id IS NOT NULL
ORDER BY score DESC
LIMIT %(k)s;
