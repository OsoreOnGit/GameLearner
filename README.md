# GameLearner 2.9 Alpha — Ask GameLearner

GameLearner is an experimental Android ARM64 gameplay assistant. Enroll a game you permit it to control, enable accessibility, then use it only where automation is allowed. Vision and learning run on the phone.

## Try a move or ask a question

With your game selected, choose **Ask GameLearner** on Home or **Ask** on the floating controls. Play pauses while you type. Questions and commands use an on-device English parser. The three question buttons work without a model.

- **Colors** scans the game crop. It shows the dominant colors, counts distinct shapes and lists their approximate positions. **Tools → Check vision** lets you tap the still frame to inspect a color and hex value. A color can be present without being a playable control.
- **Why?** explains the latest decision or wait. **Learned** summarizes completed, learning-enabled runs for this game and goal. You can inspect individual outcomes in **Playlists**.
- Use **Try one move**, or type “tap the leftmost red piece”, “hold jump”, “move left” or “drag red to blue”. Color names select shapes by hue and position. Object nouns such as “piece” cannot prove what the shape represents. In the supported spool puzzle, “tap blue spool” checks the exposed yarn and space first. A one-off board swipe does not change your saved input mode.
- For a broader instruction with an installed local vision model, try “plan how to reach the platform”. Review the suggestion. **Do it** approves one move. **Skip** cancels it. Missing targets and unsupported commands never start unrestricted play.
- After the move, GameLearner checks the next screen and pauses. Rate uncertain results with **Last good** or **Last wrong**. A rating also updates the corresponding playlist entry. Press **Play** to resume Autoplay.

Autoplay can now try a bounded set of moves on repeated colored pieces with a game counter or a well-aligned multicolor grid. It offers less certain shapes for review. It checks the color again before touching and uses the color and screen region to compare results across runs. GameLearner records a local reaction when the target changes while at least two other landmarks remain in place. A score increase in the same part of the screen can then confirm progress. A changed shape alone stays inconclusive. Failed inputs and unclear results can shift priority to a different control. This is an experimental heuristic. Check the captured frame and the proposed target, particularly in games with ads or animated backgrounds.

To test the capture and touch path on your device, open **Practice** from Home. The green target should move. Use **Ask → Colors**, then type “tap green” to test a single move. Practice checks that the next green target is at a new position and keeps this diagnostic separate from your game history.

## First run in 2.9

Select an installed game on Home, enable game controls, then tap **Autoplay**. Open the playable board in the selected game. The panel reports the image source, frames received, control candidates found and touches completed by Android. A completed touch does not prove that the game acted on it. Progress requires separate evidence. **Activity log** on Home shows recent decisions while the service remains active. Check its contents before sharing.

- **Automatic** can try visible buttons, regular match-three layouts, supported spool layouts and a recognized lower-left movement stick. It checks controls again on a fresh image before moving. An unlabeled icon can trigger a review prompt. Skip it if uncertain.
- **Input mode → Swipe board** is a per-game choice for games controlled by swiping across the middle. Enable it only on a game where those gestures make sense. It also requires visible board detail and checks for unsafe targets. Revert to Automatic for other control layouts.
- If Android takes time to open the game, GameLearner now waits up to about 40 seconds. On a slow scan it can refresh a stale result once, using only identical pixels, labels, capture source and geometry. The spool scanner can adapt to a tall portrait layout when the colored numbered row confirms the spacing. If the local model throws an error, discovery can use visual controls during a short cooldown.
- A proposed move awaiting review shows a green ring around its start point. **Do it** approves that one suggestion. The app checks the game again before dispatch. **Skip** rejects the suggestion.
- **See frame** pauses to inspect the captured image. **Show move** lets you demonstrate a control. For games with unfamiliar mechanics, use a local vision model or **Watch me**. Open Settings to check discovery, learning and review preferences.
- **Live display** starts an optional MediaProjection session with Android consent each time. Choose the entire display. This can include notifications and private content. Hide those first. While sharing, GameLearner requests frames only for a verified foreground game, hides its controls and crops to the game before analysis. Images are processed in memory. No video or audio is recorded. Stop from the floating panel, system sharing control or notification. Leaving the game ends sharing after a short focus grace period. Pause suspends Autoplay but can leave sharing active until Stop. A stopped stream needs fresh consent. Ordinary Autoplay needs no screen sharing.
- **Feedback** offers an animated game scene, new start cue, haptics and existing result cues. Reduce motion and sound settings apply to the new controls.

Game rendering and model acceleration are independent. GPU and CPU games can both expose their graphics through Android capture. Protected content, occlusions, unsupported layouts, unusual display scaling, time-sensitive actions and unseen game rules can still prevent play. Check the preview before depending on automation.

## Getting Play moving

1. Select your game. For Combo Game’s Yarn Loop, keep its default goal to use the dedicated spool solver. The other similarly named titles have separate profiles.
2. Under **Settings → Play preferences**, enable **Learn automatically** and **Discover new controls and follow tutorials**. Keep **Review each suggested move** off for autonomous play. With review on, a suggestion waits until you tap **Do it** or **Skip**.
3. Start **Autoplay** on Home or **Play** in the floating panel. Supported buttons, movement instructions and the Combo Game solver work without a downloaded model. Add a local vision model for unfamiliar screens. Use **Watch me** to demonstrate controls the game does not label.

### What’s new in 2.7

- **Autoplay** works with enrolled games. It combines existing saved moves, the selected local vision model when available, and on-device proposals from the current screen. New controls include common sports, racing, combat and direction buttons. Visible tutorials can also point to two named objects for a drag. Ambiguous prompts, payments, ads and actions crossing restricted regions remain subject to the existing guards.
- For **match-three** games, put “match 3” in the goal or game notes if the title does not say it. A small solver can recognize a settled regular grid of separated, strongly colored square tiles and find adjacent swaps that would make lines. It checks the board again immediately before moving. Irregular boards, special pieces and game-specific mechanics can require the local model or a demonstration.
- **Playlists** automatically group executed gestures by game and session. Pause or stop Autoplay, then open Playlists on Home or Learning. Tap the date to switch runs. Replay, step, scrub or filter for progress or setbacks. Playback shows touch paths and timing on a scaled diagram with a shorter gap between moves. It cannot operate the game. Older sessions keep their text history.
- **What I learned** summarizes assessed moves for the displayed game and goal. The latest 2,400 attempts from completed, learning-enabled sessions can affect the ranking of current controls. Sequences need results from two or more runs. Uncertain outcomes break chains and do not count as failures. When exploration is on, an unclear outcome temporarily favors a different verified control during that session. Score and counter changes are observations and can have other causes. A progress count does not prove a game was mastered.
- **Settings → Feedback** lets you turn sounds and haptics on or off and reduce animation. The floating panel shows recent outcomes, recalled moves and retries. Three bundled original interface cues play locally when the ringer is in normal mode. Haptics use Android’s system feedback preferences.

Playlists are local Learning Lab history, including when learning is off. They contain normalized gestures, decision text, results and timing, without screen video. Clearing the selected game’s learning data removes its playlists. Existing learning backups do not include these replays. Autoplay cannot guarantee useful moves in every game, particularly with hidden or protected graphics, ambiguous objectives or fast real-time input. Use **Review each suggested move** when trying a new game.

### Check GPU-rendered games

On Android 14 and later, **Games → Game graphics → Capture source** saves an individual selection for each game. **Automatic** can switch from a game-window screenshot to the visible display crop for Yarn, a detected drawing surface, an empty play area or repeated idle scans. Older devices use display capture. The display path hides GameLearner controls, checks the selected game window and crops to its bounds. It does not read private GPU buffers or override protected content.

In **Check vision**, compare the actual still image with your game. On supported devices, **Use display** and **Use window** save your selection and refresh the paused preview. Try the display if the preview shows the interface without the moving game. Close the preview and press Play when the image looks correct. The Combo Game preview shows locally recognized spool targets and estimated space when it can read the board. Game graphics and GPU acceleration for the AI model have separate controls.

### Changes in 2.6.1

- Careful mode continues to use the on-device spool scanner without a vision model. Play checks split conveyor counters, looks more closely at small numbers and can recognize a nearly cleared board. One confirmed empty rack slot can accommodate an independent spool. The solver checks color and number again before dispatch. The status explains which information or space is missing.
- A missed press gives a different visible move priority. Play can retry once on a freshly checked screen. A skipped suggestion, explicit correction or loss is not a missed press. A timed session can rescan without treating ordinary waits as errors.
- Play can follow explicit swipe directions, use supported named buttons and recognize a free retry even when the game-over heading is unclear. A score increase at a consistent position can supply evidence of progress when the same gameplay button is visible at the executed target on both frames. A named spool tutorial limits the solver to the requested color. A later defeat no longer penalizes the last four successful spools.
- No random tapping. A full belt, unresolved linked spools, unrelated apps, ads and purchases remain off limits. Unidentified targets can still require a model or a demonstration. Visual clues and transferred control suggestions still require review.

## Changes in 2.6

- Watch holds recent button events while it reads a new frame. Each click still needs a matching button on an earlier screen. Saving a demonstration corrects the coordinates and timing of a closely matched AI suggestion while preserving previous ratings. Nearby small buttons can stay separate.
- Vision looks for neutral and outlined controls, and uses finer detail on small or sparse screens. A small Shop shortcut alongside gameplay indicators can stay visible while you play. It remains off limits along with payment prompts and detected ads.
- **Learning** shows how many steps are linked and how many visual clues await review. The map can show both fingers. Only confirmed gestures appear there.
- When you show the same labeled control on two different screens, Play can suggest it on another level. The button must be visible and near its usual position. This works with common gameplay labels such as Jump and Dodge during review or without a local model. You approve each new match before the gesture is sent.
- In review, **Skip** passes over the suggestion and **Do it** accepts it. **Last good** and **Last wrong** apply to the move that already ran. A new level or a return to gameplay after a move can separate consecutive victories.

## Find your way around

- **Home** opens Watch me, Play, Teach, Check vision and Practice. Tap the selected game to change it. The session card shows observed outcomes and recalled moves. The floating panel starts compact on a fresh installation. Drag its title to move it or tap **Tools** for more actions.
- **Games** lets you search installed apps by title or package, enroll a game, change its goal, and set the session pace, duration and targets.
- **Learning** shows totals for the game and a map of up to 80 recently added, confirmed controls for the current goal. Browse the examples using **Previous** and **Next**. Tap **All** to see the whole group. Portrait and landscape have separate maps. Dot positions are relative to the game window. No screenshot is needed.
- **Settings** manages Android access, model downloads, play preferences, reduced motion and diagnostics. A model is optional for Watch. Use **Practice → Tools → Tap test** to check touch delivery. Leaving the Practice screen stops its session.

Watch now retains a failed save for retry while the service is running. A saved demonstration that matches a prior AI move updates the existing example and keeps its feedback. Restored backups retain confirmed Watch examples and negative corrections. The floating panel accepts taps again after leaving Guided. The app checks battery, temperature and session time again before sending a reviewed move.

## Learn from a play session

1. Select the game and goal. On **Home**, use **Watch me**. You can also choose **Tools → Watch me** in the game. Autonomous play pauses.
2. Play normally. **Watch** observes Android button clicks and long clicks. If a drawn button changes and returns to its usual appearance twice, Watch may suggest a tap. The counter includes these visual clues. Even with review turned off, Play asks before using a clue. Check its location and skip moving scenery or animations. Tap the heading to move the bar between the top and bottom, or drag it clear of game controls.
3. If the counter stays at zero or you want to show swipes, tap **Guided**. A gold border marks the input area. Wait for **Ready**, then tap, hold or drag for up to four seconds. You can use two overlapping fingers in a single gesture. The app checks the screen and sends the move to the game after you lift. Wait for **Ready** again. Use **Watch** to return to passive observation.
4. **Undo** removes the last distinct example from the lesson. It does not undo the move in the game. Choose **Save** once to keep the lesson for this game and goal, or **Discard** to keep none of it. Press **Play** on the same goal to use saved examples. Enable **Review each suggested move** for the first run. Use **Last wrong** to correct recalled moves.

**What it learns.** GameLearner pairs each demonstrated gesture with the screen before it. A close match can recall a gesture. Adjacent demonstrations up to eight seconds apart can teach which move should come next. Play checks the current screen and target again at every step. Repeated controls seen in different scenes can guide the local model, which must still check the current target. The Yarn solver can favor a demonstrated spool among eligible moves. Examples carry human feedback and do not automatically earn a win. The app never runs a recorded sequence on a timer.

**Limits.** Native events identify the center of a button and an approximate long press. Many games draw their own controls without sending Android click events. Guided works with these games but adds delay. Fast presses, three or more fingers and gestures near the screen edges may be missed. Continuous joystick input is unsupported. Visual clues are estimates and can miss controls or mistake animations for button presses. Leave the lesson before entering private information. Recognition can miss ads or restricted screens.

**Local storage.** Save retains visual descriptors, normalized gestures and feedback on the phone. No screen video, raw screenshots or typed input are saved by Watch. A lesson pauses after 10 minutes, 150 distinct examples, leaving the game, or a detected restricted screen. Save or discard the pending examples before starting another session. Stopping the service discards unsaved examples.

## When the game looks fine but a control is missed

1. In **Games**, choose **Careful** for small labels. In **Settings**, enable **Learn automatically**, **Discover new controls and follow tutorials** and **Review each suggested move** while testing.
2. Choose **Home → Check vision** or use **Tools → Check vision**. Play pauses. The preview shows the actual frame, capture method, size and recognition counts. It closes after 45 seconds and stays paused.
3. Tap the paused image at the missed control. The preview reports its position, the label it read or a message if it found nothing there. Preview taps never go to the game. Blue boxes show text. Gold boxes show possible controls, including native buttons and colored shapes. Green rings identify candidates from the free-control rules before checks against your previous outcomes. A model can see other game elements. A shape alone never authorizes a tap.
4. Close the preview. Use **Teach** to demonstrate one missed tap, hold or swipe. A demonstration is saved only after the screen is checked again and Android reports the gesture completed. Press **Play** to resume. Use **Last wrong** if a move was a bad choice.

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

**Clear this game's memory** asks before clearing all local examples, tutorial clues, corrections and run history for that game. JSON backups stream saved examples, visual clues, linked moves and lifetime scores. Restore accepts 2.5 backups, validates individual entries and rolls back on an incomplete file. The previous limits of 10,000 rows and 24 MB have been removed. They do not include session logs or tutorial clues.

## Trying it on a device

1. Use the signed update from [GitHub Actions](https://github.com/OsoreOnGit/GameLearner/actions) for the main branch. Install over the existing app to retain its local data.
2. Choose a game and goal. Enable **Learn automatically** and **Review each suggested move**.
3. Play a familiar section, allow each move to settle and stop the session. Repeat with the same goal. Reopen Learning Lab and check the trend counts.
4. Change goals and verify the new goal has separate results. Switch back to see the earlier history. Use **Last wrong** to reject a move or **Teach** to demonstrate a better one.

## Build and checks

The repository reconstructs the Android project from the original 0.2 archive and the ordered patches in [build-update.yml](.github/workflows/build-update.yml). [Ask GameLearner](patches/v29/color-agent.patch) follows [Vision and movement](patches/v28/vision-studio.patch), [Autoplay and playlists](patches/v27/game-playlists.patch) and [Active play](patches/v261/active-play.patch), [Watch and Vision](patches/v26/watch-vision.patch), [Game Dashboard](patches/v25/dashboard.patch), [Watch Me](patches/v24/watch.patch), [Game Vision](patches/v23/vision.patch) and [Session Memory](patches/v22/session-memory.patch). The workflow verifies the patch checksum, exercises the SQLite query against the production schema, renders the four tabs and playlist under Robolectric, runs Android unit tests and lint, and checks the package name and version.

Pushes to `codex/**` run the checks with a temporary debug key. Only `main` builds the update with the original signing certificate and uploads the installable APK. The editable source archive can be opened in Android Studio. Use JDK 17, Android SDK 36 and Build Tools 35.0.0. From the extracted Android project run `./gradlew testDebugUnitTest lintDebug assembleDebug`.

The app retains the Context Lab vision and tutorial features, per-game profiles, on-device models, session targets, resource protection, and the Yarn puzzle solver. Automated tests cannot establish device-specific gameplay quality, thermal performance or reliable recognition of every game screen.
