# GameLearner 2.2 Alpha — Session Memory

GameLearner is an experimental Android ARM64 gameplay assistant. Enroll a game you permit it to control, enable accessibility, then use it only where automation is allowed. Vision and learning run on the phone.

## What carries over

When you press Play, GameLearner reads up to 12 completed learning runs for the selected game and goal. It uses the existing local Learning Lab records, including compatible 2.1 history. No database reset or new model download is required.

- Each saved move gets one vote per run. Repeating a move many times in one session cannot establish a trend.
- Two recent runs with progress give an already eligible move priority on a closely matching screen. Two recent runs with only negative outcomes suppress it, even if it accumulated older successes.
- A recent setback or mixed result favors other eligible moves and prompts a model recheck when available. Your explicit corrections have priority. The original checks for matching screens, gesture targets and sufficient evidence still apply.
- Pending, interrupted, unknown and learning-disabled attempts supply no votes. The app skips incomplete runs. Its previous lifetime scores are kept separately.
- Equivalent swipes still match when their paths contain different numbers of samples. Tutorial handling separates words in an OCR sentence from standalone controls and checks explicit swipe directions.

**Learning → Open Learning Lab → Across sessions** shows trends for the selected goal. The rest of the report covers the game across goals. Results are estimates based on observed outcomes. The app does not train model weights or guarantee that a move succeeds.

**Clear this game's memory** asks before clearing all local examples, tutorial clues, corrections and run history for that game. JSON backups contain saved examples and lifetime scores. They do not include session logs or tutorial clues.

## Trying it on a device

1. Use the signed update from [GitHub Actions](https://github.com/OsoreOnGit/GameLearner/actions) for the main branch. Install over the existing app to retain its local data.
2. Choose a game and goal. Enable **Learn automatically** and **Review each suggested move**.
3. Play a familiar section, allow each move to settle and stop the session. Repeat with the same goal. Reopen Learning Lab and check the trend counts.
4. Change goals and verify the new goal has separate results. Switch back to see the earlier history. Use **Wrong** to reject a move or **Teach** to demonstrate a better one.

## Build and checks

The repository reconstructs the Android project from the original 0.2 archive and the ordered patches in [build-update.yml](.github/workflows/build-update.yml). The 2.2 changes are in [session-memory.patch](patches/v22/session-memory.patch). The workflow verifies the patch checksum, exercises the SQLite query against the production schema, runs Android unit tests and lint, and checks the package name and version.

Pushes to `codex/**` run the checks with a temporary debug key. Only `main` builds the update with the original signing certificate and uploads the installable APK. The editable source archive can be opened in Android Studio. Use JDK 17, Android SDK 36 and Build Tools 35.0.0. From the extracted Android project run `./gradlew testDebugUnitTest lintDebug assembleDebug`.

The app retains the Context Lab vision and tutorial features, per-game profiles, on-device models, session targets, resource protection, and the Yarn puzzle solver. Automated tests cannot establish device-specific gameplay quality, thermal performance or reliable recognition of every game screen.
