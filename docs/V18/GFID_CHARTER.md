# Global Football Intelligence Database (GFID)

Core asset: verified historical results and published future fixtures worldwide. Prioritize data engineering over new prediction models. Start with available 2022-present datasets; extend backwards according to verified coverage and rights. Cover international tournaments, continental club competitions, domestic tiers 1-4 and cups. Future fixtures are published schedules, never invented matches.

Canonical entities: country, competition, season, team, alias, fixture, fixture_revision, result, source, observation, snapshot, quality_event. Use stable internal identifiers and explicit provider mappings. Preserve scheduled kickoff changes, postponements, cancellations and regulation-time results as append-only observations. Store UTC timestamps plus source timezone and observed/available timestamps; unknown remains unknown. Separate future fixture records from final result labels and frozen pre-match features.

Initial operational targets: daily historical reconciliation, future schedule rolling 30-day refresh, matchday refresh subject to source limits; retain provenance and immutable snapshots. Measure coverage against independently enumerated competition schedules, freshness, duplicate rates, identity resolution, and result completeness. Never infer worldwide completeness from source file counts. Free lawful sources first; verify reuse rights; no access-control bypass or paid procurement without approval.

Acceptance: actual normalized records persisted across runs, fixture revision tracking, result reconciliation, identity joins and model-ready snapshots. Keep V18 research isolated from V17 production until certified. No new prediction algorithms until data gateway acceptance.
