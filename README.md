# GameLearner · Adaptive Lab 0.6

A local-first Android game-playing experiment for the Galaxy S26 Ultra and other compatible ARM64 phones.

## Install
Open [GitHub Actions](https://github.com/OsoreOnGit/GameLearner/actions), select the latest successful build, and download the signed APK artifact. Install over the existing GameLearner app; do not uninstall if you want to preserve your models and memory. Android accessibility permissions are still required.

## 0.6
- Conservative OCR + color/exterior-grid fast path for the observed Combo Game Yarn Loop layout; local vision model fallback.
- Semantic, game/goal-isolated outcome memory; unresolved actions are retained while the puzzle settles.
- Free menu recovery, exponential backoff, thermal and low-battery protection, three pacing profiles.
- Live session dashboard, refreshed saved-memory counters, copyable diagnostics and compact floating controls.
- A separate editable source artifact and test-report artifact from CI.

The fast detector is heuristic and does not know the exact stitch lattice or all linked-spool mechanics. Recognition uncertainty does not authorize blind gestures. Models and screenshots are processed locally; model downloads require network access. Auto-learning adjusts a policy, not the neural weights. Real-device latency, gameplay and long sessions must be validated on the phone. No automatic purchases, premium currency spending or rewarded-ad starts are intended.

## Build
The CI workflow reconstructs the project from the immutable base archive and the checked version patches, tests and lints the result, and verifies the original signing certificate before publishing the APK. Signing material is kept in an Actions secret, never in source. Use the editable source artifact for a normal Android Studio project.
