# GameLearner 2.5 Alpha — Game Dashboard

GameLearner is an experimental Android ARM64 gameplay assistant. Enroll a game you permit it to control, enable accessibility, then use it only where automation is allowed. Vision and learning run on the phone.

## Find your way around

- **Home** opens Watch me, Play, Teach, Check vision and Practice. Tap the selected game to change it. The session card shows observed outcomes and recalled moves. The floating panel starts compact on a fresh installation. Drag its title to move it or tap **Tools** for more actions.
- **Games** lets you search installed apps by title or package, enroll a game, change its goal, and set the session pace, duration and targets.
- **Learning** shows totals for the game and a map of up to 80 recently added, confirmed controls for the current goal. Browse the examples using **Previous** and **Next**. Tap **All** to see the whole group. Portrait and landscape have separate maps. Dot positions are relative to the game window. No screenshot is needed.
- **Settings** manages Android access, model downloads, play preferences, reduced motion and diagnostics. A model is optional for Watch. Use **Practice → Tools → Tap test** to check touch delivery. Leaving the Practice screen stops its session.

Watch now retains a failed save for retry while the service is running. A saved demonstration that matches a prior AI move updates the existing example and keeps its feedback. Restored backups retain confirmed Watch examples and negative corrections. The floating panel accepts taps again after leaving Guided. The app checks battery, temperature and session time again before sending a reviewed move.

## Learn from a play session

1. Select the game and goal. On **Home**, use **Watch me**. You can also choose **Tools → Watch me** in the game. Autonomous play pauses.
2. Play normally. **Watch** observes Android button clicks and long clicks. The counter shows distinct examples matched to a recent screen. Tap the heading to move the bar between the top and bottom, or drag it clear of game controls.
3. If the counter stays at zero or you want to show swipes, tap **Guided**. A gold border marks the input area. Wait for **Ready**, then use one finger for up to 1.2 seconds. The app checks the screen and sends the move to the game after you lift. Wait for **Ready** again. Use **Watch** to return to passive observation.
4. **Undo** removes the last distinct example from the lesson. It does not undo the move in the game. Choose **Save** once to confirm the whole lesson for this game and goal, or **Discard** to keep none of it. Press **Play** on the same goal to use saved examples. Enable **Review each suggested move** for the first run. Use **Wrong** to correct recalled moves.

**What it learns.** GameLearner pairs each demonstrated gesture with the screen before it. A close match can recall a gesture. Repeated controls seen in different scenes can guide the local model, which must still check the current target. The Yarn solver can favor a demonstrated spool among eligible moves. Examples carry human feedback and do not automatically earn a win. The app never runs a recorded sequence on a timer.

**Limits.** Native events identify the center of a button and an approximate long press. Many games draw their own controls without sending Android click events. Guided works with these games but adds delay. Very quick actions, simultaneous touches, long joystick drags and gestures near the screen edges may be missed. Leave the lesson before entering private information. Recognition can miss ads or restricted screens.

**Local storage.** Save retains visual descriptors, normalized gestures and feedback on the phone. No screen video, raw screenshots or typed input are saved by Watch. A lesson pauses after 10 minutes, 150 distinct examples, leaving the game, or a detected restricted screen. Save or discard the pending examples before starting another session. Stopping the service discards unsaved examples.

## When the game looks fine but a control is missed

1. In **Games**, choose **Careful** for small labels. In **Settings**, enable **Learn automatically**, **Discover new controls and follow tutorials** and **Review each suggested move** while testing.
2. Choose **Home → Check vision** or use **Tools → Check vision**. Play pauses. The preview shows the actual frame, capture method, size and recognition counts. It closes after 45 seconds and stays paused.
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

The repository reconstructs the Android project from the original 0.2 archive and the ordered patches in [build-update.yml](.github/workflows/build-update.yml). [Game Dashboard](patches/v25/dashboard.patch) follows [Watch Me](patches/v24/watch.patch), [Game Vision](patches/v23/vision.patch) and [Session Memory](patches/v22/session-memory.patch). The workflow verifies the patch checksum, exercises the SQLite query against the production schema, renders the four screens under Robolectric, runs Android unit tests and lint, and checks the package name and version.

Pushes to `codex/**` run the checks with a temporary debug key. Only `main` builds the update with the original signing certificate and uploads the installable APK. The editable source archive can be opened in Android Studio. Use JDK 17, Android SDK 36 and Build Tools 35.0.0. From the extracted Android project run `./gradlew testDebugUnitTest lintDebug assembleDebug`.

The app retains the Context Lab vision and tutorial features, per-game profiles, on-device models, session targets, resource protection, and the Yarn puzzle solver. Automated tests cannot establish device-specific gameplay quality, thermal performance or reliable recognition of every game screen.
