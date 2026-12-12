# GameLearner 2.1 Alpha — Context Lab

Experimental local-first adaptive gameplay assistant for Android ARM64. Explicitly enroll supported games and authorize accessibility controls. Use with games that permit automation.

## 2.1 Context Lab
- Combines OCR, accessible game labels, screenshot context, observed tutorial clues, and action history.
- Prioritizes recognized tutorial prompts and context-grounded exploratory actions.
- Avoids repeating ineffective attempts and revisits stalled solver states using the local model.
- Stores observed tutorial information per game and retains previous experience memory.
- Higher detail during tutorial or stalled gameplay; discovery can be disabled in settings.
- Retains version 2.0 command center, game profiles, session targets, resource guards and learning history.

This is an experimental alpha. It does not guarantee comprehension of every game or tutorial, train model weights, or bypass Android app boundaries. Actual gameplay performance requires device testing. No paid AI service required.

CI verifies patch integrity, runs Android unit tests and lint, and verifies the APK version and original signing certificate. Install over the existing signed app to preserve local data.

[GitHub Actions](https://github.com/OsoreOnGit/GameLearner/actions)
