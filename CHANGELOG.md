# CHANGELOG

## Unreleased · 2026-12-13

- Fixed research configuration startup, balanced outcome display sides independently of trained actions, removed side prompts, randomized overview locations, and separated wrong-key responses from omissions.
- Added regression tests and standardized QA and simulation trace files.

## [0.1.0] - 2026-07-27

### Added

- Implemented the four-phase standard fruit-box Slips-of-Action / Outcome Devaluation task.
- Added deterministic six-pair counterbalancing, exact repetition schedules, rotating devaluation sets, and response-time point scoring.
- Added Chinese human, QA, scripted-simulation, and sampler-simulation profiles.
- Added 12 original generated fruit assets and a reproducible asset generator.
- Added evidence artifacts, logic audit, parameter mapping, stimulus mapping, and TAPS/PsyFlow metadata.
- Added matched stimulus-devaluation baseline control and participant-level test-order counterbalancing.

### Changed

- Adapted the original spatial response keys to modern F/J keys while preserving left/right semantics.
- Isolated six standard S-R-O discriminations for a reusable baseline implementation.

### Fixed

- No prior released defects; this is the initial implementation.
