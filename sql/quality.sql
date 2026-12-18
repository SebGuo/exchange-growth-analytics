-- Attribution uses the exact final path component, never a partial match.
CREATE TABLE screened AS
WITH tagged AS (
 SELECT *, CASE WHEN path IN ('/mexc-uk','/mexcuk','/mexc-ukgb') THEN 1 ELSE 0 END AS matched
 FROM accounts
)
SELECT *,
 CASE WHEN matched=1 AND source IN ('Creators','Partners') THEN 'Conflict'
      WHEN matched=1 THEN 'Direct' WHEN source='Creators' THEN 'KOL'
      WHEN source='Partners' THEN 'BD' ELSE source END AS channel,
 CASE WHEN abuse='confirmed' THEN 'Confirmed abuse'
      WHEN abuse='review' THEN 'Abuse review'
      WHEN vpn=1 AND recheck='failed' THEN 'Failed recheck'
      WHEN vpn=1 AND recheck!='passed' THEN 'VPN pending'
      WHEN matched=1 AND source IN ('Creators','Partners') THEN 'Attribution review'
      ELSE 'Eligible' END AS status
FROM tagged;
CREATE INDEX screen_id ON screened(user_id);
CREATE INDEX tx_id ON activity(user_id);
CREATE VIEW quality AS
WITH f AS (SELECT DISTINCT user_id FROM activity WHERE kind='trade')
SELECT substr(signup,1,7) AS month,channel,status,COUNT(*) AS accounts,
 COUNT(f.user_id) AS traders,SUM(vpn) AS vpn,SUM(vpn=1 AND recheck='passed') AS passed
FROM screened LEFT JOIN f USING(user_id) GROUP BY month,channel,status;
-- Notional is executed futures size in USDT. Leverage is already reflected.
-- Amounts below are integer millionths of USDT per whole USDT of notional.
CREATE TABLE fills AS
SELECT a.*,s.channel,substr(s.signup,1,7) AS month,substr(a.day,1,7) AS trade_month,
 futures_usdt*400 AS gross_micro,
 CASE WHEN channel IN ('KOL','BD') THEN futures_usdt*240 ELSE 0 END AS share_micro
FROM activity a JOIN screened s USING(user_id)
WHERE s.status='Eligible' AND a.kind='trade';
CREATE VIEW client_month AS
SELECT user_id,channel,month,trade_month,SUM(futures_usdt) AS volume,
 SUM(gross_micro)/1000000.0 AS gross,SUM(share_micro)/1000000.0 AS payout,
 SUM(gross_micro-share_micro)/1000000.0 AS net,
 SUM(futures_usdt)>=50000000 AS vip
FROM fills GROUP BY user_id,channel,month,trade_month;
-- Individual tiers only. An affiliate channel does not identify a network owner.
CREATE VIEW tiers AS
SELECT trade_month,channel,
 CASE WHEN volume>100000000 THEN 'VVIP' WHEN vip=1 THEN 'VIP' ELSE 'Standard' END AS tier,
 COUNT(*) AS clients,SUM(volume) AS paid_usdt
FROM client_month GROUP BY 1,2,3;
CREATE VIEW waivers AS
WITH clients AS (
 SELECT user_id,MAX(kind='trade') AS paid FROM activity GROUP BY user_id
)
SELECT substr(signup,1,7) AS month,channel,status,COUNT(*) AS waived_fills,
 SUM(futures_usdt) AS excluded_usdt,COUNT(DISTINCT CASE WHEN paid=0 THEN user_id END) AS waived_only
FROM activity JOIN screened USING(user_id) JOIN clients USING(user_id)
WHERE kind='waived' GROUP BY 1,2,3;
CREATE VIEW desk AS
SELECT month,channel,trade_month,COUNT(*) AS traders,SUM(vip) AS vip,
 SUM(volume) AS volume,SUM(vip*volume) AS vip_volume,ROUND(SUM(gross),6) AS gross,
 ROUND(SUM(payout),6) AS payout, ROUND(SUM(net),6) AS net,ROUND(SUM(vip*net),6) AS vip_net
FROM client_month GROUP BY month,channel,trade_month;
CREATE VIEW routes AS
WITH v AS (SELECT user_id,SUM(futures_usdt) AS volume FROM fills GROUP BY user_id)
SELECT substr(signup,1,7) AS month,channel,path,COUNT(*) AS accounts,COUNT(v.user_id) AS traders,
 COALESCE(SUM(volume),0) AS volume FROM screened LEFT JOIN v USING(user_id)
WHERE status='Eligible' AND channel='Direct' GROUP BY month,channel,path;
