-- Q4. Were the 12 held items added in Regulation M-C actually adopted?
-- Skills shown: join to the events table, weighted average, GROUP BY, CASE pivot.
--
-- items.pct is "% of THIS Pokémon's sets holding the item". To get a ladder-wide
-- number, weight it by how popular each Pokémon is:
--   share = SUM(usage_pct * item_pct) / SUM(usage_pct)
-- = % of all Pokémon brought to ladder teams that hold the item.

WITH total AS (                      -- total usage per month (sums to ~600%: 6 Pokémon per team)
    SELECT month, SUM(usage_pct) AS total_usage
    FROM usage
    GROUP BY month
),
item_share AS (
    SELECT
        e.name AS item,
        i.month,
        SUM(u.usage_pct * i.pct) / t.total_usage AS share_pct
    FROM meta_events e
    JOIN items i ON i.item = e.stats_name
    JOIN usage u ON u.month = i.month AND u.pokemon = i.pokemon
    JOIN total t ON t.month = i.month
    WHERE e.event_type = 'item_added' AND e.regulation = 'M-C'
    GROUP BY e.name, i.month, t.total_usage
)
SELECT
    item,
    -- CASE turns the 3 month rows into 3 columns (a "pivot");
    -- COALESCE shows 0 when an item had no recorded use that month
    ROUND(COALESCE(MAX(CASE WHEN month = '2026-09' THEN share_pct END), 0), 2) AS sep,
    ROUND(COALESCE(MAX(CASE WHEN month = '2026-10' THEN share_pct END), 0), 2) AS oct,
    ROUND(COALESCE(MAX(CASE WHEN month = '2026-11' THEN share_pct END), 0), 2) AS nov
FROM item_share
GROUP BY item
ORDER BY nov DESC;
