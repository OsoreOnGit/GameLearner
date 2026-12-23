# GameLearner 2.3 Alpha — Game Vision

GameLearner is an experimental Android ARM64 gameplay assistant. Enroll a game you permit it to control, enable accessibility, then use it only where automation is allowed. Vision and learning run on the phone.

## When the game looks fine but a control is missed

1. In **Autonomous play**, choose **Careful** for small labels. Enable **Learn automatically**, **Discover new controls and follow tutorials** and **Review each suggested move** while testing.
2. Open the selected game. In the floating panel choose **Expand controls → Check vision**. Play pauses. The preview shows the actual frame, capture method, size and recognition counts. It closes after 45 seconds and stays paused.
3. Tap the paused image at the missed control. The preview reports its position, the label it read or a message if it found nothing there. Preview taps never go to the game. Blue boxes show text. Gold boxes show possible controls, including native buttons and colored shapes. Green rings identify candidates from the free-control rules before checks against your previous outcomes. A model can see other game elements. A shape alone never authorizes a tap.
4. Close the preview. Use **Teach** to demonstrate one missed tap, hold or swipe. A demonstration is saved only after the screen is checked again and Android reports the gesture completed. Press **Play** to resume. Use **Wrong** if a move was a bad choice.

**Vision.** The maximum long edge is 1,280 pixels in Fast, 1,600 in Balanced and 1,920 in Careful. GameLearner reads each fresh frame, including labels nested under other views. It tries a second high-contrast text scan on sparse screens and in Careful mode. Additional recognition can slow decisions. Previews stay on the device and are discarded on close.

**Overlays.** Clearly identified, bounded native ad banners at the top or bottom are masked before recognition and memory matching. Touch coordinates stay relative to the entire game window. Ambiguous native ad regions and recognized interstitials pause play. Close those manually and press **Play**. A game can draw ads, icons or text directly into its own surface. Recognition can miss these, and no scan can recover content hidden behind an opaque overlay.

**Learning.** Visible wins, losses and unambiguous single-step changes in a level or tutorial counter inform the previous move. Loading and restricted frames supply no positive or negative vote. A new tutorial instruction can clear a stale failed trial. When no named control is available, a matching confirmed gesture can be recalled if the current instruction supports it. The screen and target are checked again before acting.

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

The repository reconstructs the Android project from the original 0.2 archive and the ordered patches in [build-update.yml](.github/workflows/build-update.yml). [Game Vision](patches/v23/vision.patch) applies after [Session Memory](patches/v22/session-memory.patch). The workflow verifies the patch checksum, exercises the SQLite query against the production schema, runs Android unit tests and lint, and checks the package name and version.

Pushes to `codex/**` run the checks with a temporary debug key. Only `main` builds the update with the original signing certificate and uploads the installable APK. The editable source archive can be opened in Android Studio. Use JDK 17, Android SDK 36 and Build Tools 35.0.0. From the extracted Android project run `./gradlew testDebugUnitTest lintDebug assembleDebug`.

The app retains the Context Lab vision and tutorial features, per-game profiles, on-device models, session targets, resource protection, and the Yarn puzzle solver. Automated tests cannot establish device-specific gameplay quality, thermal performance or reliable recognition of every game screen.
