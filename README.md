# GameLearner · Learning Lab 0.8 (preview)

Local-first adaptive gaming experiment for Android ARM64. Explicitly enroll compatible games and authorize accessibility controls; the app never intentionally controls other packages. Prefer games that permit automation. No paid AI service is required.

## 0.8
- Correctly applies and checks the 0.7 universal game library patch; APK metadata is verified before publication.
- Persistent per-game session and decision history with observed progress, negative and uncertain outcomes; no screenshots in reports.
- Adaptive audit frequency for remembered moves, a settling interval for unchanged puzzle screens, and bounded repeated-action suppression.
- Learning Lab report with per-source performance, recent decisions, and copyable history.
- Per-game memory restore from compatible exports: transactional validation, maximum-counter merge for matching rows, and cache invalidation. Only import backups you trust.
- Existing Yarn solver, local AI fallback, heat/battery protection, and original app signing remain.

The game engine is experimental. Observed progress is not a confirmed win, and model weights are not retrained. No real-device performance claims until tested. Session history keeps approximately 250 sessions and 20,000 recent attempts per game; reusable experience memory is separate. Source and test reports are published through CI. Install the signed APK over an existing installation to preserve models and memory.

[GitHub Actions](https://github.com/OsoreOnGit/GameLearner/actions)
