-- Project 90-day contribution per activated user. Four 15-day blocks after D29.
-- q=0.70 is a sensitivity assumption, not an observed retention rate.
CREATE VIEW performance AS
WITH ratios AS (
 SELECT *,100.0*ft/n AS adoption_pct,100.0*ft7/NULLIF(eligible7,0) AS activation7_pct,
 100.0*r1/NULLIF(e1,0) AS d1_pct,100.0*r7/NULLIF(e7,0) AS d7_pct,100.0*r30/NULLIF(e30,0) AS d30_pct,
 CASE WHEN mature THEN spend END AS spend30,
 CASE WHEN mature THEN spend/NULLIF(ft30,0) END AS cac30,
 revenue/n AS arpu30,100*(contribution-spend)/NULLIF(spend,0) AS roi30_pct,
 (contribution+late*(0.7+0.49+0.343+0.2401))/NULLIF(ft30,0) AS ltv90_proxy
 FROM metrics
)
SELECT *,activation7_pct-LAG(activation7_pct) OVER(PARTITION BY channel ORDER BY month) AS delta7_pp
FROM ratios ORDER BY month,channel;
