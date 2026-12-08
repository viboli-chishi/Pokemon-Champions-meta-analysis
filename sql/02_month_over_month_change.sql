-- Q2. Which Pokémon rose and fell the most from October to November?
-- Skill shown: window function LAG() for month-over-month change.

WITH monthly AS (
    SELECT
        pokemon,
        month,
        usage_pct,
        -- LAG looks at the previous row for the same Pokémon (ordered by month),
        -- so prev_usage = last month's usage. It is NULL for the first month.
        LAG(usage_pct) OVER (PARTITION BY pokemon ORDER BY month) AS prev_usage
    FROM usage
)
SELECT
    pokemon,
    ROUND(prev_usage, 1)             AS oct_usage,
    ROUND(usage_pct, 1)              AS nov_usage,
    ROUND(usage_pct - prev_usage, 1) AS change_pts   -- change in percentage points
FROM monthly
WHERE month = '2026-11'
  AND (usage_pct >= 5 OR prev_usage >= 5)            -- only Pokémon that matter (5%+ in either month)
ORDER BY change_pts DESC;                            -- biggest risers first, biggest fallers last
