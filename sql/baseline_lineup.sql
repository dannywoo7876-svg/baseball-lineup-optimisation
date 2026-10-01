WITH season_stats AS (
    SELECT
        id,
        SUM(b_pa) AS total_pa,
        SUM(b_ab) AS total_ab,
        SUM(b_h) AS hits,
        SUM(b_h - b_d - b_t - b_hr) AS singles,
        SUM(b_d) AS doubles,
        SUM(b_t) AS triples,
        SUM(b_hr) AS home_runs,
        SUM(b_w) AS walks
    FROM batting
    WHERE team = 'TOR'
      AND gametype = 'regular'
      AND stattype = 'value'
      AND date BETWEEN 20250327 AND 20250928
    GROUP BY id
)
SELECT
    b.b_lp AS batting_order,
    b.id,
    p.first || ' ' || p.last AS player_name,
    s.total_pa,
    s.total_ab,
    s.hits,
    s.singles,
    s.doubles,
    s.triples,
    s.home_runs,
    s.walks
FROM batting AS b
LEFT JOIN allplayers AS p
    ON b.id = p.id
JOIN season_stats AS s
    ON b.id = s.id
WHERE b.gid = 'SEA202505100'
  AND b.team = 'TOR'
  AND b.stattype = 'value'
  AND b.b_seq = 1
  AND b.b_lp BETWEEN 1 AND 9
ORDER BY b.b_lp;