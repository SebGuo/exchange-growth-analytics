[Sebastian Guo](https://github.com/SebGuo) &nbsp; / &nbsp; **M02** &nbsp; / &nbsp; Growth strategy &nbsp; / &nbsp; [Case study](https://sebguo.github.io/cases/m02/) · [Portfolio](https://sebguo.github.io/)

# Growth Strategy & Unit Economics

**Customer acquisition, retention and channel profitability on a UK futures platform**

**[Live dashboard ↗](https://sebguo.github.io/exchange-growth-analytics/results/)** · [Quality rules](sql/quality.sql) · [Cohorts](sql/cohorts.sql) · [Financial metrics](sql/performance.sql)

[![UK channel economics with cohort and funnel comparisons](dashboard-preview.jpg)](https://sebguo.github.io/exchange-growth-analytics/results/)

Where should the next dollar of acquisition spend go? Compare seven channels after account review, partner payouts and a common 30-day observation window.

**MEXC responsibilities and results.** Managed $300,000+ across 30+ UK campaigns. In Q4 2025, customer acquisition cost fell 25% and marketing ROI rose 35% versus Q3. The public model below illustrates budget allocation using generated records.

**Jul 2025 – Dec 2025** · 12,023 registrations and 4,211 first traders before review · $300,000 modelled spend · Synthetic account records

**Reading the results.** The UK [app distribution study](https://github.com/SebGuo/global-app-distribution-operations) uses the same accounts. Channel and registration route describe different attributes of each signup. The public model illustrates budget choices and does not reproduce historical quarterly changes in acquisition cost or marketing ROI.

## Executive summary

**Test a small shift from paid social to paid search.** In the July–November model, search delivered nine more first paid traders on $28,500 less spend. Its larger advantage came from the fees those customers generated.

| First 30 days after signup | First paid traders | Retained fees | Acquisition spend | Contribution after spend | ROI |
|---|---:|---:|---:|---:|---:|
| Paid search | 572 | $238,766 | $44,000 | $194,766 | 442.7% |
| Paid social | 563 | $97,077 | $72,500 | $24,577 | 33.9% |

Across all seven channels, the model generated $929,445.58 in gross fees. After $202,552.28 in partner payouts and $250,000 in acquisition spend, $476,893.30 remained before other operating costs. December’s $50,000 is excluded until every signup has 30 days of follow-up.

**Next test.** Keep total spend fixed. Randomly assign comparable UK regions to the existing mix or a small reallocation. Expand only if contribution per region improves without a fall in day-30 retention. Check whether the result holds after removing large-client months.

| Evidence | Decision | What to check next |
|---|---|---|
| 771 flagged accounts cleared every check | Keep secondary review | Track false exclusions and review time |
| 369 accounts traded only on waived fees | Require a paid fill for activation | Reconcile [waived fills](results/waivers.csv) by channel |
| Large-client months contributed 61% of business development fees retained | Stress-test the channel before scaling | Recalculate returns without those months |

[Source cohorts](results/cohorts.csv) · [Channel SQL](sql/performance.sql)

## Business context and data sources

This case draws on my experience with UK exchange growth, customer activation and channel budgets. The pre-review totals of **12,023 registrations and 4,211 first traders** are reported operating benchmarks. The public release constructs example records at that scale. It contains no production exports, customer identifiers, IP addresses or private affiliate contracts. The three UK route labels and the fee and segmentation parameters are case inputs, not a statement of current public exchange policy. The model allocates $300,000 across six months. All distributions, flags, other counts and financial results below are generated case outputs.

The [Jan 2025 – Jun 2025 event study](https://github.com/SebGuo/event-commercial-analytics) covers offline acquisition. The two studies use independent datasets. Keep their customer counts, budgets and revenue separate.

## Acquisition and customer quality

### Account review and paid activation

| Mutually exclusive outcome | Signups | First traders |
|---|---:|---:|
| Before review | 12,023 | 4,211 |
| Confirmed incentive abuse | 154 | 57 |
| Abuse review | 49 | 19 |
| Failed recheck | 73 | 21 |
| VPN pending | 165 | 50 |
| Eligible | 11,582 | 4,064 |

The raw conversion rate is 35.02%. Screening the example records yields 35.09%. The gross count remains available for audit. The analysis excludes unresolved accounts from both numerator and denominator, retains their acquisition spend and never deletes source records. A failed check is not an abuse verdict. A refreshed snapshot can change eligibility retroactively. Use dated snapshots for historical decisions.

### Referral rewards after account review

I checked regional eligibility, reviewed reward lists and followed up on suspected incentive abuse. A referral form records a claim. It cannot establish the inviter, confirm a paid trade or prove an award is due.

[Run the standalone SQLite example](referral_review.sql) to reconcile two illustrative rounds. It reduces ten submissions to eight round–invitee claims. One has already been paid. Two different inviters claim the same invitee in another case, so that claim waits for review. Only one new $5 award is ready. This example assumes a separate entitlement for each round and does not add spend to the acquisition model.

| Check | Decision |
|---|---|
| Repeated form or existing ledger entry | Count one claim per offer and invitee. Suppress a second payment. |
| Conflicting referrals or missing eligibility evidence | Keep the claim on hold and retain the reason. |
| Ineligible market, self-referral or waived fees only | Apply the offer terms independently of account risk. |
| Final approval | Recheck the payout ledger at settlement and enforce a unique offer–invitee key. |

For a different decision, see [whether incentives bring existing customers back](https://github.com/SebGuo/customer-reactivation-analytics).

### Channel attribution

**Attribution.** Normalise case and remove query strings, fragments and trailing slashes. Match only a complete final path component: /mexc-uk, /mexcuk or /mexc-ukgb. A match sets Direct unless it conflicts with Creators (KOL) or Partners (BD), in which case hold for attribution review. Other referrals remain Referral. Organic remains distinct. Direct here means identifiable house invitation traffic. Missing referrers alone do not prove direct acquisition. Pass pre-resolved source codes when there is no known path. Review precedence is confirmed abuse, suspected abuse, failed or pending VPN recheck, attribution conflict, eligible. Never infer abuse from mere VPN use, low activity or a single trade.

## Retention and customer value

### Cohort windows

**Preserve separate clocks.** Acquisition uses signup month, retention starts on first trade, and large-client status resets each trading month. December registrations have incomplete 30-day follow-up and do not enter the financial comparison. December fills still count in December volume.

- **Quarterly comparisons.** December lacks full 30-day observation. A Q4 versus Q3 comparison of complete quarters requires later follow-up. For an interim view use October–November versus July–August, dividing total spend by total paid activations and calculating ROI from aggregate retained fees and spend. These case results cannot verify historical marketing performance.

### Trading volume and customer segments

The **7.22 billion USDT** figure is simulated fee-bearing futures volume for new accounts only. It excludes spot trades and existing customers. It cannot be used to estimate total UK trading volume. The 4,211 first traders set the scale of the case. Its activation metric requires a paid fill. A waived fill never starts the retention clock.

- [Zero-fee audit](results/waivers.csv) groups excluded fills by registration month, channel and screening outcome. The example excludes 952 fills totalling 15,334,669 USDT. Of the original accounts, 369 had waived fills only. Classify each fill upstream using its pair, execution time and actual fee status.
- [Monthly tiers](results/tiers.csv) use paid executed volume per person. VIP starts at 50M USDT and the illustrative VVIP threshold is above 100M. VIP totals in the trading desk include VVIP. Network tiers require independent partner books, available only in the event study.

A large client has **at least 50,000,000 USDT** of eligible futures volume in one UTC calendar month. Account IDs are the counting unit. An account qualifying in two months contributes two client-months but only one client in each month. No automatic fee discount applies in this case. The dashboard aggregates monthly counts and fee concentration for selected signup cohorts. It does not expose account-level rankings.

## Channel profitability and budget allocation

### Fee revenue after partner payouts

| Route | Gross rate | Partner share of fees | Retained per 1 million USDT |
|---|---:|---:|---:|
| KOL or BD | 0.04% | 60% once | 160 USDT |
| Official direct | 0.04% | 0% | 400 USDT |
| Other channels | 0.04% | 0% assumed pending specific terms | 400 USDT |

Use absolute executed notional as reported after leverage. Do not multiply by leverage again. Count each filled leg once, never add an assumed closing leg. Gross fee = notional × 0.0004. KOL or BD gets 0.00024 of notional. Retained fees before other costs equal 0.00016 of attributed notional. Gross, payout and retained amounts are calculated in millionths of USDT per fill. Fees in this case exclude any separate maker/taker schedules, rebates, discounts, funding, taxes and other expenses. Retained fees are not profit.

### Operating decisions

1. **Keep the review queue separate.** A VPN flag alone does not demonstrate abuse. Of 1,025 flagged accounts, 784 passed the extra check and 771 also cleared the other gates. Rejecting every flagged account would have removed 771 eligible signups. Only an upstream adjudication can label a confirmed incentive abuser.
2. **Track owned links separately.** The three direct routes yield 696 eligible registrations and 307 first traders. Keep their acquisition costs in CAC. The absence of referral commission does not make acquisition free.
3. **Test channel resilience before scaling.** In this example, 61% of BD retained fees come from qualifying large-client months. Per-channel averages can hide dependence on a few accounts. Compare net fees both with and without those months. Before expanding direct acquisition, test incremental spend on matched segments and measure 30-day contribution and retention. The channel differences here are descriptive.

## Measurement and implementation

### Metrics and observation windows

- **results/quality.csv** gives signup month, channel, review status, raw registrations, distinct traders and VPN outcomes. **results/routes.csv** breaks out eligible house links. **results/desk.csv** gives trade month by signup cohort and channel, executed volume, gross, payout, net and qualifying client-month metrics. Sum across signup cohorts for a calendar month.
- **results/cohorts.csv** contains 42 signup cohort/channel rows. n, kyc, funded, ft and repeaters count users reaching each sequential stage by cutoff. Same-day repeat fills count. ft7 / eligible7 covers days 0–6 after signup. r1/e1, r7/e7 and r30/e30 count trades on the exact day after first trade among clients observed long enough. LAG compares the prior available cohort in percentage points.
- Complete signup months use days 0–29 for economics. CAC = full cohort spend / eligible first traders within 30 days. ARPU = gross fees / eligible registrations. ROI = (retained fees − acquisition spend) / spend. This comparison assumes 1 USDT per USD. Gross figures in desk.csv include all fills through cutoff, so they will differ from 30-day amounts.
- LTV is a restricted 90-day proxy. Divide the sum of retained 30-day fees and four projected 15-day blocks by 30-day first traders. Blocks use days 15–29 retained fees multiplied by successive powers of q. The slider starts at 70%. This carry-forward assumption is not measured retention. Zero denominators are blank.

### Input validation and data contracts

For an authorised local dataset, keep all private files outside this repository. Use three CSVs in this exact column order. Use pseudonymous IDs, no addresses or IPs, UTC dates and complete reporting months. Apply contract ownership and identity verification upstream.

| File | Columns | Contract |
|---|---|---|
| accounts.csv | user_id, signup, source, path, vpn, recheck, abuse | Unique account. Source is Referral, Creators, Partners, Paid social, Paid search or Organic. Pass the path only, or a dash. VPN is 0 or 1. Recheck is na, pending, passed or failed. Abuse is clear, review or confirmed. |
| activity.csv | event_id, user_id, kind, day, futures_usdt | Unique numeric event, kind kyc, deposit, trade (fee-bearing) or waived (zero-fee). Each trade or waived row is one executed futures fill in whole USDT of absolute notional. Non-trades use zero. Exclude spot, cancellations and duplicate fills upstream. |
| spend.csv | month, channel, spend_cents | YYYY-MM, final attributed channel, integer USD cents of acquisition spend excluding revenue shares. One row per eligible signup month/channel key. |

The supported unit is whole USDT. Retain production precision upstream or adapt the integer scale before use near the threshold. Only use event records for accounts registered in the input period. The engine rejects missing or unmatched spend keys. For groups fully removed by screening, reconcile stranded spend separately before publishing financial results. This is a cohort analysis, not an all-exchange settlement ledger.

~~~bash
python3 run.py --data ../private-input --out ../private-report --start 2025-07-01 --end 2025-12-31
~~~

### SQL and Python pipeline

- **run.py** validates inputs and executes quality.sql before passing eligible rows to **engine.py**. **test_case.py** covers window edges, repeat trades, invalid funding, link conflicts, threshold equality, cross-month resets and payout reconciliation. Use access controls on non-public outputs. HTML includes aggregate data.

### Run the dashboard and tests

Download the repository and open **results/index.html** in a browser. GitHub displays the source of HTML files. The standalone dashboard filters by signup month and channel and exports the filtered cohorts. All input CSVs are included. Python 3.10+ and SQLite 3.25+ are sufficient.

~~~bash
python3 run.py
python3 test_case.py
~~~

Optional rebuild of public inputs only (overwrites inputs). The reference uses Python 3.12 and fixed seeds. Run the tests on the bundled fixture.

~~~bash
python3 make_data.py
python3 run.py
node test_dashboard.js
~~~

The last command optionally uses Node 18+ to test dashboard logic without a browser. The seeded generator fixes raw activation, assigns review flags, varies trading intensity and creates a heavy volume tail. Flags are illustrative, not inferred from customer behaviour. No analytics claim should be taken as an abuse detection accuracy estimate.


### Try the analysis

[Watch a 30-second example](https://sebguo.github.io/agent-skills/media/exchange-analytics-pro.mp4) · [Check acquisition cost per first fee-paying trader on Agensi](https://www.agensi.io/r/SEBASTIANXYGUO?to=/skills/exchange-business-analytics-pro&utm_source=gh_m02_en_exchange1)
