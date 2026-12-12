from pathlib import Path
root = Path("GameLearner")
base = root / "app/src/main/java/app/gamelearner"
def change(path, edits):
    s = path.read_text()
    for old,new in edits:
        if s.count(old)!=1:
            raise RuntimeError(f"{path}: missing or ambiguous anchor {old[:160]!r}")
        s = s.replace(old,new,1)
    path.write_text(s)
change(root/"app/build.gradle.kts", [
    ('versionCode = 4','versionCode = 5'),
    ('versionName = "0.4.0-preview"','versionName = "0.5.0-preview"'),
    ('dependencies {','dependencies {\n    implementation("com.google.mlkit:text-recognition:16.0.1")')])
main = base/"MainActivity.kt"
main.write_text(main.read_text().replace("PREVIEW 0.4","PREVIEW 0.5").replace("About adaptive preview 0.4","About adaptive preview 0.5"))
service = base/"access/PlayerService.kt"
service.write_text(service.read_text().replace("GAMELEARNER 0.4","GAMELEARNER 0.5"))
change(base/"ai/LocalModel.kt", [
    ('fun describe(imageJpeg: ByteArray, prompt: String): String =\n        infer(imageJpeg, prompt, jsonSchema = null)',
     'fun describe(imageJpeg: ByteArray, prompt: String, maxOutputTokens: Int = 320): String =\n        infer(imageJpeg, prompt, jsonSchema = null, maxOutputTokens = maxOutputTokens)'),
    ('private fun infer(imageJpeg: ByteArray, prompt: String, jsonSchema: String?): String {',
     'private fun infer(imageJpeg: ByteArray, prompt: String, jsonSchema: String?, maxOutputTokens: Int = 320): String {'),
    ('maxOutputToken = 320,\n                    enableResponseFormat', 'maxOutputToken = maxOutputTokens.coerceIn(128, 768),\n                    enableResponseFormat'),
    ('maxOutputToken = 320,\n                    responseFormat', 'maxOutputToken = maxOutputTokens.coerceIn(128, 768),\n                    responseFormat')])
change(base/"agent/ExperienceStore.kt", [
    ('AdaptivePolicy.sameAction(it.candidate.recall.action, action) &&',
     '(!action.stateSummary.startsWith("Y5|") || YarnMeta.parse(it.candidate.recall.action.stateSummary)?.let { old -> YarnMeta.parse(action.stateSummary)?.let { fresh -> old.state == fresh.state && old.move == fresh.move } } == true) &&\n                AdaptivePolicy.sameAction(it.candidate.recall.action, action) &&'),
    ('    data class Stats(val states: Int, val positive: Long, val negative: Long)',
     '''    /** Semantic evidence is read from the same persistent, game-and-goal-scoped DB. */
    internal fun yarnEvidence(game: String, goal: String, state: String, move: String, feature: String): YarnEvidence {
        loadScope(game, goal)
        var eg=0L; var eb=0L; var gg=0L; var gb=0L; var hb=0L
        for (stored in cache) {
            val r=stored.candidate.recall
            val m=YarnMeta.parse(r.action.stateSummary) ?: continue
            if (m.feature == feature) {
                gg += r.autoGood.toLong() + r.good.toLong()*2
                gb += r.autoBad.toLong() + r.bad.toLong()*2
            }
            if (m.state == state && m.move == move) {
                eg += r.autoGood.toLong() + r.good.toLong()*3
                eb += r.autoBad.toLong()
                hb += r.bad.toLong()
            }
        }
        return YarnEvidence(eg,eb,gg,gb,hb)
    }

    data class Stats(val states: Int, val positive: Long, val negative: Long)''')])
controller=base/"agent/PlayController.kt"
change(controller, [
    ('    private val memory = ExperienceStore(service)',
     '    private val memory = ExperienceStore(service)\n    private val screenReader = ScreenReader()\n    private val yarnEpisode = java.util.ArrayDeque<Long>()'),
    ('worker.execute { memory.close() }','worker.execute { screenReader.close(); memory.close() }'),
    ('val known = AdaptivePolicy.pick(memories, key)',
     'val yarnGame = game.packageName == "com.combo.yarnflow" && requestedGoal == game.defaultGoal\n                val words = if (game.id == "practice") emptyList() else screenReader.read(frame.bitmap)\n                if (!isCurrent(token)) return@execute\n                val menuPhase = FreeMenuPolicy.phase(words.map { it.text })\n                val menuMove = screenReader.menu(words, menuPhase)\n                val known = if (yarnGame || menuPhase != "unknown") null else AdaptivePolicy.pick(memories, key)'),
    ('if (previous != null && !changed && !dynamic) {',
     'if (previous != null && !changed && !dynamic && game.packageName != "com.combo.yarnflow") {'),
    ('} else if (known != null && (!needAudit || !settings.hasModel())) {',
     '''} else if (yarnGame) {
                    val scope = memoryGoal(game, requestedGoal)
                    // OCR handles obvious transitions first; model is needed only for a puzzle or ambiguous screen.
                    val observed = if (menuPhase != "unknown") YarnState(menuPhase,-1,-1,emptyList(),emptyList()) else {
                        if (!settings.hasModel()) {
                            main.post { if (isCurrent(token)) pause("Download a local vision model for Yarn Loop puzzles.") }
                            return@execute
                        }
                        main.post { if (isCurrent(token)) service.setStatus("Yarn: reading exposed colors, spools and slots") }
                        initializeModel()
                        if (!isCurrent(token)) return@execute
                        YarnVision.observe(model, frame, words)
                    }
                    if (!isCurrent(token)) return@execute
                    val oldMeta = previous?.action?.let { YarnMeta.parse(it.stateSummary) }
                    if (previous != null && oldMeta != null) {
                        val outcome = YarnPolicy.outcome(oldMeta, observed,
                            YarnVision.area(frame.bitmap, oldMeta.board, oldMeta.color), changed)
                        memory.markOutcome(previous.id, outcome, learningEnabled)
                        if (learningEnabled && outcome == "progress") {
                            yarnEpisode.addLast(previous.id)
                            while (yarnEpisode.size > 4) yarnEpisode.removeFirst()
                        }
                        if (observed.phase == "loss") {
                            // Delayed loss signal: recent moves that filled rack space can be bad
                            // even if they removed a few stitches. Penalize distinct recent rows.
                            if (learningEnabled) yarnEpisode.toList().distinct().filter { it != previous.id }.forEach {
                                memory.markOutcome(it, "failure", true)
                            }
                            yarnEpisode.clear()
                        } else if (observed.phase == "win") yarnEpisode.clear()
                    } else if (previous != null && previous.action.stateSummary.startsWith("MENU5|")) {
                        memory.markOutcome(previous.id, if (changed && observed.phase == "play") "progress"
                            else if (!changed) "no_change" else "unknown", learningEnabled)
                    }
                    val menu = menuMove ?: screenReader.menu(words, observed.phase)
                    if (observed.phase == "blocked") {
                        action = GameAction("pause", confidence=1.0, reason="Ad, shop, or purchase screen; manual dismissal required.")
                        source = "yarn"
                    } else if (menu != null) {
                        action = menu
                        source = "menu"
                        if (observed.phase in setOf("loss","win","menu")) yarnEpisode.clear()
                    } else if (observed.phase != "play") {
                        action = GameAction("wait", durationMs=1400, confidence=1.0,
                            reason="Yarn ${observed.phase}: waiting for a recognized free control or stable board")
                        source = "yarn"
                    } else {
                        val selected = YarnPolicy.choose(observed) { m ->
                            val semantic = memory.yarnEvidence(game.packageName,scope,observed.fingerprint,m.id,m.feature(observed.freeRack))
                            val tap = GameAction("tap",listOf(TouchPoint(m.x/100f,m.y/100f)),120,.90)
                            if (AdaptivePolicy.rejected(tap,memories,key)) semantic.copy(humanBad=semantic.humanBad+1) else semantic
                        }
                        if (selected == null) {
                            action = GameAction("wait", durationMs=1500, confidence=1.0,
                                reason="Yarn: no confirmed safe spool (rack ${observed.freeRack}, belt ${observed.freeBelt}, candidates ${observed.moves.size})")
                        } else {
                            val meta=YarnMeta(observed.fingerprint,selected.id,selected.feature(observed.freeRack),
                                selected.color,selected.capacity,observed.freeRack,
                                YarnVision.area(frame.bitmap,observed.board,selected.color),observed.board)
                            val ev=memory.yarnEvidence(game.packageName,scope,meta.state,meta.move,meta.feature)
                            action=GameAction("tap",listOf(TouchPoint(selected.x/100f,selected.y/100f)),120,.90,
                                "Yarn ${selected.color} ${selected.reachable}/${selected.capacity}; rack ${observed.freeRack}; learned +${ev.exactGood}/-${ev.exactBad}",
                                meta.encode())
                        }
                        source="yarn"
                    }
                } else if (menuMove != null && requestedGoal == game.defaultGoal) {
                    action=menuMove
                    source="menu"
                    if (previous != null) memory.markOutcome(previous.id,
                        if (menuPhase == "win") "progress" else if (menuPhase == "loss") "failure" else "unknown", learningEnabled)
                } else if (known != null && (!needAudit || !settings.hasModel())) {'''),
    ('val rejected = AdaptivePolicy.rejected(action, memories, key)',
     'val rejected = action.kind in setOf("tap","hold","swipe") && AdaptivePolicy.rejected(action, memories, key)'),
    ('if (source == "memory") recalledSteps++',
     'if (source == "memory" || (source == "yarn" && action.reason.contains("learned +") && !action.reason.contains("learned +0/-0"))) recalledSteps++'),
    ('if (game.id == "xp_hero") 300L else 850L)',
     'if (source == "yarn") 2500L else if (source == "menu") 1700L else if (game.id == "xp_hero") 300L else 850L)'),
    ('if (action.kind == "wait") {\n            frame.bitmap.recycle()\n            retry(token, "Waiting · ${action.reason}", action.durationMs)',
     '''if (action.kind == "wait") {
            frame.bitmap.recycle()
            if (source == "yarn" && sessionLimit == Long.MAX_VALUE) {
                // A moving conveyor or a temporary unknown screen must not consume the error budget.
                service.setStatus(action.reason)
                main.postDelayed({ if (isCurrent(token)) observe(token) }, action.durationMs.coerceAtLeast(1000))
            } else retry(token, "Waiting · ${action.reason}", action.durationMs)'''),
    ('            val game = profile\n', '            val game = profile\n') if False else
    ('                val needAudit = previous != null && (previous.source == "model" && changed && stepNumber % 4 == 0 ||\n                    previous.source == "memory" && stepNumber % 6 == 0)',
     '                val needAudit = previous != null && changed')])
# Keep pending outcome if model decoding fails rather than losing the transition.
s=controller.read_text()
old='''if (error !is CancellationException) main.post { if (isCurrent(token)) retry(token, explain(error), 1500) }'''
new='''if (error !is CancellationException) main.post { if (isCurrent(token)) retry(token, explain(error), 1500) }'''
# No behavior change for cancellation; the dedicated path uses conservative outcome checks.
# Strengthen generic continuous menu guidance without changing JSON schema.
change(base/"agent/AgentPrompt.kt", [
    ('Wait if loading. done only for verified completion; keep playing a continuous goal.',
     'Wait if loading. For continuous goals, a win screen is not done: tap a clearly free Next/Continue; after defeat select clearly free Retry/Restart; on home choose free Play/Start. Never tap an ad or paid continue. done only for an explicitly finite goal.')])
for name in ("YarnPolicy.kt","YarnVision.kt"):
    (base/"agent"/name).write_text((Path("patches/v05")/name).read_text())
(root/"app/src/test/java/app/gamelearner/agent/YarnPolicyTest.kt").write_text(Path("patches/v05/YarnPolicyTest.kt").read_text())
