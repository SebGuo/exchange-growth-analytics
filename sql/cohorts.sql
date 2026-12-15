-- All dates are UTC calendar dates. Event IDs order ties within a day.
CREATE INDEX event_sequence ON events(user_id,kind,day,event_id);
CREATE TEMP TABLE stages AS
WITH k AS (
 SELECT u.*,MIN(e.day) AS verified FROM users u LEFT JOIN events e
 ON u.user_id=e.user_id AND e.kind='kyc' AND e.day>=u.signup GROUP BY u.user_id
), d AS (
 SELECT k.*,MIN(e.day) AS funded FROM k LEFT JOIN events e
 ON e.user_id=k.user_id AND e.kind='deposit' AND e.day>=k.verified GROUP BY k.user_id
)
SELECT d.*,substr(signup,1,7) AS month FROM d;
CREATE TEMP TABLE trades AS
SELECT s.user_id,s.signup,e.day,e.fee_cents,e.cost_cents,
 ROW_NUMBER() OVER(PARTITION BY s.user_id ORDER BY e.day,e.event_id) AS seq,
 MIN(e.day) OVER(PARTITION BY s.user_id) AS first_day
FROM stages s JOIN events e ON e.user_id=s.user_id AND e.kind='trade' AND e.day>=s.funded;
CREATE INDEX trade_user ON trades(user_id);
-- Reduce to one row per user before joining acquisition spend.
CREATE TEMP VIEW per_user AS
SELECT s.*, MIN(first_day) AS first_day,
 MAX(CASE WHEN seq=2 THEN day END) AS second_day,
 MAX(CASE WHEN t.day=date(first_day,'+1 day') THEN 1 ELSE 0 END) AS r1,
 MAX(CASE WHEN t.day=date(first_day,'+7 days') THEN 1 ELSE 0 END) AS r7,
 MAX(CASE WHEN t.day=date(first_day,'+30 days') THEN 1 ELSE 0 END) AS r30,
 SUM(CASE WHEN t.day<date(s.signup,'+30 days') THEN fee_cents ELSE 0 END) AS rev,
 SUM(CASE WHEN t.day<date(s.signup,'+30 days') THEN fee_cents-cost_cents ELSE 0 END) AS margin,
 SUM(CASE WHEN t.day>=date(s.signup,'+15 days') AND t.day<date(s.signup,'+30 days')
 THEN fee_cents-cost_cents ELSE 0 END) AS late_margin
FROM stages s LEFT JOIN trades t USING(user_id) GROUP BY s.user_id;
CREATE TABLE metrics AS
WITH base AS (
 SELECT month,channel, COUNT(*) AS n, COUNT(verified) AS kyc,COUNT(funded) AS funded,
 COUNT(first_day) AS ft,COUNT(second_day) AS repeaters,
 SUM(date(signup,'+6 days')<=cutoff) AS eligible7,
 SUM(CASE WHEN date(signup,'+6 days')<=cutoff AND first_day<date(signup,'+7 days') THEN 1 ELSE 0 END) AS ft7,
 SUM(CASE WHEN date(first_day,'+1 day')<=cutoff THEN 1 ELSE 0 END) AS e1,
 SUM(CASE WHEN date(first_day,'+7 days')<=cutoff THEN 1 ELSE 0 END) AS e7,
 SUM(CASE WHEN date(first_day,'+30 days')<=cutoff THEN 1 ELSE 0 END) AS e30,
 SUM(r1) AS r1,SUM(r7) AS r7,SUM(r30) AS r30,
 CASE WHEN date(month||'-01','+1 month','-1 day','+29 days')<=cutoff THEN 1 ELSE 0 END AS mature,
 COUNT(CASE WHEN first_day<date(signup,'+30 days') THEN 1 END) AS ft30,
 SUM(rev)/100.0 AS revenue,SUM(margin)/100.0 AS contribution,SUM(late_margin)/100.0 AS late
 FROM per_user CROSS JOIN config GROUP BY month,channel
)
SELECT b.month,b.channel,n,kyc,funded,ft,repeaters,eligible7,ft7,e1,r1,e7,r7,e30,r30,mature,
 CASE WHEN mature THEN ft30 END AS ft30, CASE WHEN mature THEN revenue END AS revenue,
 CASE WHEN mature THEN contribution END AS contribution, CASE WHEN mature THEN late END AS late,
 spend_cents/100.0 AS spend FROM base b JOIN spend USING(month,channel);
