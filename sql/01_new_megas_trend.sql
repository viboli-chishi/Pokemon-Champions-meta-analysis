-- Q1. How did the 6 Megas added in Regulation M-C trend from September to November?
-- Joins the events table (which Megas were new) to monthly usage.

SELECT u.pokemon, u.month, u.rank, u.usage_pct
FROM meta_events m
JOIN usage u ON m.stats_name = u.pokemon
WHERE m.event_type = 'mega_added'
ORDER BY u.pokemon, u.month;

-- Finding: 5 of the 6 new Megas peaked in their launch month (September) and then fell.
-- Salamence-Mega dropped from 40.8% to 20.0%. Garchomp-Mega-Z was the only one to grow
-- (7.5% -> 13.6%); it is also one of Salamence-Mega's top counters in the counters table.
