# GFID_ACCEPTANCE_STANDARD_V1.0
Effective planning baseline: 2026-12-08. Owner: JPi V18. Status: approved for repository adoption by user; targets are planning gates, not measured achievements.

## Scope and priority
P0 data engineering; freeze new prediction algorithms, retain interface/regression tests. Historical match date >= 2020-01-01, through latest completed match; published future fixtures only. Worldwide domestic tiers 1–2, international competitive national-team and continental club competitions. Exclude tiers >=3 and friendlies from core training. Preserve existing archives but exclude out-of-scope rows from current inputs. Lawful free sources, verified reuse rights, no odds dependency. Keep V17 production unchanged.

## Milestones
| Gate | Deliverable | Target date |
|---|---|---|
| M1 | Independent competition inventory, source registry, rights and gap register | 2026-12-15 |
| M2 | Historical results and fixtures, >=99% match completeness | 2026-12-29 |
| M3 | Canonical competition, season, team, alias and fixture identity; 100% certified formal inputs | 2027-01-07 |
| M4 | Incremental fixture/result/status updates, freshness gates | 2027-01-22 |
| M5 | Deep team and match intelligence, explicit missingness | 2027-02-06 |
| M6 | Durable storage, backups, recovery, failover and automatic repair | 2027-02-06 |
| M7 | Real fixture end-to-end data contract and 30 consecutive days unattended acceptance | 2027-03-08 |

## Mandatory metrics
| ID | Metric | Threshold |
|---|---|---|
| DE-A01 | Registered target competitions / independently enumerated target competitions | 100% |
| DE-A02 | Covered target competitions / target competitions | >=95% |
| DE-A03 | Complete historical matches / independently expected historical matches in covered competitions | >=99% |
| DE-A04 | Captured published future fixtures / independently expected published fixtures | >=99% |
| DE-A05 | Captured current China lottery fixtures / official offered fixtures | 100% |
| DE-A06 | Correct audited core field values / audited core field values | >=99.9% |
| DE-A07 | Certified team identities / formal input team identities | 100% |
| DE-A08 | Duplicate formal fixture records / formal fixture records | 0% |
| DE-A09 | Unresolved conflicts / formal input records | 0% |
| DE-A10 | Traceable formal records / formal records | 100% |
| DE-A11 | Rights-reviewed used sources / used sources | 100% |
| DE-A12 | Populated applicable required fields / applicable required fields | 100% |
| DE-A13 | Populated applicable extended intelligence fields / applicable extended fields | >=95% |
| DE-A14 | Successful scheduled updates / expected scheduled updates, including missed runs | >=99% |
| DE-A15 | Future information leakage incidents | 0 |
| DE-A16 | Passed backup restoration tests / required tests | 100% |
| DE-A17 | Consecutive unattended acceptance days | 30 |
| DE-A18 | Passed required formal data interface tests / required tests | 100% |

Independent denominators, evidence snapshots, sample design and metric definitions must be recorded. Empty or unknown denominator is BLOCKED, never PASS. No self-referential coverage. Coverage exceptions remain visible; no silent scope reduction. Accuracy must be audited against independent authoritative evidence. Rights or identity uncertainty quarantines records.

## Freshness targets
| Data | Poll cadence | Max delay after source publication |
|---|---|---|
| China lottery fixtures | 15 min | 30 min |
| Global future fixtures | hourly | 2 h |
| Results | 15 min | 60 min |
| Recent form | after match | 2 h |
| Team strength | daily | 24 h |
| Injury/suspension on match day | hourly | 2 h |
| Official lineup near kickoff | 5 min | 15 min |
| Postponement/cancellation | 15 min | 30 min |
| Backup | daily | 24 h since last successful backup |

Unknown publication time is unknown freshness, not PASS. Respect source limits and rights; inability to meet targets is a blocker, not permission to bypass access controls.

## Data contract
Required applicable fields: canonical fixture and team IDs, competition, season, round, home/away, kickoff UTC with source timezone, status, regulation-time score for completed matches, provenance, observed/available timestamps, raw SHA-256, version. Preserve extra time and shootout separately; never substitute for regulation score. Unknown kickoff or score semantics must not be guessed. Future fixtures have no result label.
Extended fields: last eight competitive matches, home/away attack and defense, strength, goal timing, xG/xGA, CPI, injury/suspension, lineup, schedule density, tactical tags, motivation evidence, weather/venue. Unknown injury is not no injury. Missingness is explicit; no fabricated values.
Preserve immutable raw evidence, append-only revisions, frozen pre-match snapshots, strict as-of joins, source-specific licensing isolation.

## Acceptance and evidence
Each M1–M7 requires actual persisted data and reproducible evidence, not merely green CI or code existence. Final gate G = product(M1..M7), each 0 or 1; all mandatory DE-A01..18 must PASS. BLOCKED and UNKNOWN count as not passed. Retain run IDs, timestamps, hashes, independent denominators, query results, audit reports, defect register, recovery evidence and version log. No new prediction models before data acceptance. No formal release based on unverified inputs. 90-day plan is provisional, constrained by lawful free coverage, quotas and storage; never weaken gates to meet dates.
