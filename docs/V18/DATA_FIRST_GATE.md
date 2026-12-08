# V18 Data-first engineering gate

Priority: live data acquisition and reproducible snapshots before adding prediction models.

P0: obtain current China sports lottery fixtures from permitted sources; verify event identities, kickoff, coverage and freshness. P0: acquire historical results and team identity mapping; generate as-of snapshots and reject stale or empty feeds. P1: acquire recent form and venue statistics. P1: acquire independently sourced injuries and lineups; unknown is not confirmed absence. P2: acquire licensed xG and player metrics.

Use lawful free sources first; record source URL, collection timestamp, HTTP status, parse counts, schema, raw hash, normalized hash, and failure reason. Distinguish source access from data reuse permission. Never bypass access controls. User-supplied snapshots are fallback research inputs, not evidence of autonomous collection.

Acceptance: unattended live fixture collection, identity mapping, historical feature join, independent odds-free prediction, archived output, and verified delivery. Require three consecutive daily runs as an initial engineering acceptance target, not a statistical guarantee. No new model expansion until live acquisition and feature join pass; existing regression and repair work may continue. Keep V17 production unchanged until separate approval gates pass.
