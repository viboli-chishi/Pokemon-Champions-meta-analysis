-- Q3. Did Mega Charizard Y's rise come with a Primarina partnership?
-- Skill shown: CTEs (WITH ... AS) and a "lift" calculation.
--
-- pair_pct    = % of Charizard-Mega-Y teams that also have Primarina
-- primarina   = Primarina's overall usage (% of all teams)
-- lift        = pair_pct / primarina. Lift > 1 means they appear together
--               more often than chance; lift = 2 means twice as often.

WITH zard AS (                       -- Charizard-Mega-Y usage per month
    SELECT month, usage_pct AS zard_usage
    FROM usage
    WHERE pokemon = 'Charizard-Mega-Y'
),
pair AS (                            -- how often Primarina is on Charizard's teams
    SELECT month, pct AS pair_pct
    FROM teammates
    WHERE pokemon = 'Charizard-Mega-Y' AND teammate = 'Primarina'
),
prim AS (                            -- Primarina's overall usage
    SELECT month, usage_pct AS primarina_usage
    FROM usage
    WHERE pokemon = 'Primarina'
)
SELECT
    z.month,
    ROUND(z.zard_usage, 1)                   AS charizard_y_usage,
    ROUND(p.pair_pct, 1)                     AS pct_with_primarina,
    ROUND(pr.primarina_usage, 1)             AS primarina_usage,
    ROUND(p.pair_pct / pr.primarina_usage, 2) AS lift
FROM zard z
JOIN pair p  ON p.month  = z.month
JOIN prim pr ON pr.month = z.month
ORDER BY z.month;
