SELECT
    id,
    SUM(b_pa) AS total_pa,
    SUM(b_ab) AS total_ab,
    SUM(b_h) AS hits,
    SUM(b_h) - SUM(b_d) - SUM(b_t) - SUM(b_hr) AS singles,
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
HAVING SUM(b_pa) >= 250
ORDER BY total_pa DESC;

SELECT id, first, last, team
FROM allplayers
LIMIT 10;

SELECT
    id,
    COUNT(*) AS row_count
FROM allplayers
GROUP BY id
HAVING COUNT(*) > 1;

SELECT
    b.id,
    p.first || ' ' || p.last AS player_name,
    SUM(b.b_pa) AS total_pa,
    SUM(b.b_ab) AS total_ab,
    SUM(b.b_h) AS hits,
    SUM(b.b_h - b.b_d - b.b_t - b.b_hr) AS singles,
    SUM(b.b_d) AS doubles,
    SUM(b.b_t) AS triples,
    SUM(b.b_hr) AS home_runs,
    SUM(b.b_w) AS walks
FROM batting AS b
LEFT JOIN allplayers AS p
    ON b.id = p.id
WHERE b.team = 'TOR'
  AND b.gametype = 'regular'
  AND b.stattype = 'value'
  AND b.date BETWEEN 20250327 AND 20250928
GROUP BY b.id, p.first, p.last
HAVING SUM(b.b_pa) >= 250
ORDER BY total_pa DESC;

SELECT
    id,
    b_lp,
    b_seq,
    b_pa
FROM batting
WHERE gid = 'TOR202503270'
  AND team = 'TOR'
ORDER BY b_lp, b_seq;

WITH candidates AS (
    SELECT id
    FROM batting
    WHERE team = 'TOR'
      AND gametype = 'regular'
      AND stattype = 'value'
      AND date BETWEEN 20250327 AND 20250928
    GROUP BY id
    HAVING SUM(b_pa) >= 250
)
SELECT
    b.gid,
    b.date,
    COUNT(DISTINCT b.id) AS eligible_starters
FROM batting AS b
JOIN candidates AS c
    ON b.id = c.id
WHERE b.team = 'TOR'
  AND b.gametype = 'regular'
  AND b.stattype = 'value'
  AND b.date BETWEEN 20250327 AND 20250928
  AND b.b_seq = 1
  AND b.b_lp BETWEEN 1 AND 9
GROUP BY b.gid, b.date
HAVING COUNT(DISTINCT b.id) = 9
   AND COUNT(DISTINCT b.b_lp) = 9
ORDER BY b.date, b.gid
LIMIT 10;

SELECT
    b.b_lp AS batting_order,
    b.id,
    p.first || ' ' || p.last AS player_name
FROM batting AS b
LEFT JOIN allplayers AS p
    ON b.id = p.id
WHERE b.gid = 'SEA202505100'
  AND b.team = 'TOR'
  AND b.stattype = 'value'
  AND b.b_seq = 1
  AND b.b_lp BETWEEN 1 AND 9
ORDER BY b.b_lp;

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