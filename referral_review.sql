-- Standalone SQLite example. All IDs, rounds and award amounts are fictional.
-- The unique reward key here is (round, invitee). Adapt it to the approved terms.
WITH submissions(round, inviter, invitee) AS (
  VALUES ('R1','A','B'), ('R1','A','B'), ('R1','C','D'),
         ('R1','E','D'), ('R1','F','F'), ('R1','G','H'),
         ('R1','J','K'), ('R2','A','B'), ('R2','L','M'), ('R2','N','P')
),
checks(round, invitee, market_ok, review, paid_fill) AS (
  VALUES ('R1','B',1,'clear',1), ('R1','D',1,'clear',1),
         ('R1','F',1,'clear',1), ('R1','H',0,'clear',1),
         ('R1','K',1,'pending',1), ('R2','B',1,'clear',1),
         ('R2','M',1,'clear',0)
),
paid_ledger(round, invitee) AS (VALUES ('R1','B')),
claims AS (
  SELECT round, invitee, count(*) AS submissions, count(DISTINCT inviter) AS referrers,
         max(inviter=invitee) AS self_claim
  FROM submissions GROUP BY round, invitee
),
decisions AS (
  SELECT c.round, c.invitee, c.submissions,
    CASE WHEN l.invitee IS NOT NULL THEN 'already paid'
         WHEN c.referrers > 1 THEN 'review attribution'
         WHEN c.self_claim = 1 THEN 'exclude self-referral'
         WHEN v.market_ok = 0 THEN 'outside offer'
         WHEN v.review = 'confirmed abuse' THEN 'excluded after review'
         WHEN v.review IS NOT 'clear' OR v.market_ok IS NOT 1 OR v.paid_fill IS NULL THEN 'hold'
         WHEN v.paid_fill != 1 THEN 'no paid fill'
         ELSE 'ready' END AS decision
  FROM claims c
  LEFT JOIN checks v USING(round, invitee)
  LEFT JOIN paid_ledger l USING(round, invitee)
)
SELECT *, CASE WHEN decision='ready' THEN 500 ELSE 0 END AS proposed_cents
FROM decisions ORDER BY round, invitee;
