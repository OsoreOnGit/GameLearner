"""Version 0.6: native vision fast path, settled outcomes, menu recovery, runtime and UI."""
from pathlib import Path
root=Path("GameLearner")
base=root/"app/src/main/java/app/gamelearner"
v=Path("patches/v06")
def edit(path, pairs):
    s=path.read_text()
    for old,new in pairs:
        # When an anchor begins with indentation, match the full indentation
        # rather than accidentally matching the same code in a deeper block.
        anchored="\n"+old
        if old.startswith(" ") and s.count(anchored)==1:
            s=s.replace(anchored,"\n"+new,1)
        elif s.count(old)==1:
            s=s.replace(old,new,1)
        else:
            raise RuntimeError(f"{path}: expected exactly one anchor {old[:150]!r}, found {s.count(old)}")
    path.write_text(s)

for name in ("PuzzleIntelligence.kt","YarnFastScanner.kt","SessionMonitor.kt"):
    (base/"agent"/name).write_text((v/name).read_text())
(root/"app/src/test/java/app/gamelearner/agent/PuzzleIntelligenceTest.kt").write_text((v/"PuzzleIntelligenceTest.kt").read_text())

edit(root/"app/build.gradle.kts",[
    ("versionCode = 5","versionCode = 6"),
    ('versionName = "0.5.0-preview"','versionName = "0.6.0-preview"')])
edit(base/"Settings.kt",[
    ('    fun hasModel(): Boolean', '''    var pace: Int
        get() = prefs.getInt("pace_v6", 0).coerceIn(0,2)
        set(value) { prefs.edit().putInt("pace_v6", value.coerceIn(0,2)).apply() }
    var protectBattery: Boolean
        get() = prefs.getBoolean("battery_guard_v6", true)
        set(value) { prefs.edit().putBoolean("battery_guard_v6", value).apply() }
    var compactControls: Boolean
        get() = prefs.getBoolean("compact_controls_v6", false)
        set(value) { prefs.edit().putBoolean("compact_controls_v6", value).apply() }
    fun hasModel(): Boolean''')])

policy=base/"agent/YarnPolicy.kt"
edit(policy,[
    ("val board: List<Int>, val moves: List<YarnMove>)", "val board: List<Int>, val moves: List<YarnMove>, val boardKey: String = \"\")"),
    ('.joinToString(":").hashCode().toUInt().toString(16)', '.let { if(boardKey.isBlank()) it else it+boardKey }.joinToString(":").hashCode().toUInt().toString(16)'),
    ('''            Regex("\\\\b(purchase|subscribe|subscription|watch ad|watch video|rewarded ad|buy now|shop)\\\\b").containsMatchIn(t) -> "blocked"''',
     '''            Regex("\\\\b(purchase|subscribe|subscription|buy now|confirm payment|payment method)\\\\b").containsMatchIn(t) -> "blocked"'''),
    ('''            Regex("\\\\b(paused|game paused)\\\\b").containsMatchIn(t) -> "paused"
            else -> "unknown"''',
     '''            Regex("\\\\b(paused|game paused)\\\\b").containsMatchIn(t) -> "paused"
            Regex("\\\\b(level select|select level|main menu|start game)\\\\b").containsMatchIn(t) -> "menu"
            Regex("\\\\b(watch ad|watch video|rewarded ad|shop)\\\\b").containsMatchIn(t) -> "blocked"
            else -> "unknown"'''),
    ('"loss" -> n in setOf("retry", "try again", "restart", "restart level", "retry level", "play again")',
     '"loss" -> n in setOf("retry", "try again", "restart", "restart level", "retry level", "play again", "retry for free", "free retry")'),
    ('"win" -> n in setOf("next", "next level", "continue", "play next", "claim", "collect")',
     '"win" -> n in setOf("next", "next level", "continue", "play next", "continue for free", "claim", "collect")')])

vision=base/"agent/YarnVision.kt"
edit(vision,[
    ("    fun read(bitmap: Bitmap): List<ScreenWord> = try {",'''    private var ocrKey=""
    private var ocrAt=0L
    private var ocrWords: List<ScreenWord> = emptyList()
    fun read(bitmap: Bitmap, key: String = ""): List<ScreenWord> {
        val now=android.os.SystemClock.elapsedRealtime()
        if(key.isNotBlank() && key==ocrKey && now-ocrAt<1800L && ocrWords.isNotEmpty())return ocrWords
        val words=readFresh(bitmap)
        ocrKey=key;ocrAt=now;ocrWords=words
        return words
    }
    private fun readFresh(bitmap: Bitmap): List<ScreenWord> = try {'''),
    ('''        val result = Tasks.await(reader.process(InputImage.fromBitmap(bitmap, 0)), 4, TimeUnit.SECONDS)''',
     '''        // The native OCR task can outlive a timeout. Give it independent ownership.
        val input = bitmap.copy(Bitmap.Config.ARGB_8888, false)
            ?: throw IllegalStateException("Cannot copy screenshot for OCR")
        val task = try { reader.process(InputImage.fromBitmap(input, 0)) }
            catch(error: Exception){ input.recycle();throw error }
        task.addOnCompleteListener { if(!input.isRecycled)input.recycle() }
        val result = Tasks.await(task, 4, TimeUnit.SECONDS)'''),
    ('''            w.x in 12..88 && w.y in 25..91 && FreeMenuPolicy.accepts(phase, w.text) &&
                words.none { other -> other != w && abs(other.x - w.x) <= 21 &&
                    abs(other.y - w.y) <= 7 && FreeMenuPolicy.risky(other.text) }''',
     '''            w.x in 12..88 && w.y in 22..93 && FreeMenuPolicy.accepts(phase, w.text) &&
                !FreeMenuPolicy.risky(w.text) &&
                words.none { other -> other != w && abs(other.x - w.x) <= 18 &&
                    abs(other.y - w.y) <= maxOf(4,w.h+2) && FreeMenuPolicy.risky(other.text) }'''),
    ('''        val text = raw.trim().removePrefix("```json").removePrefix("```").removeSuffix("```").trim()
        val o = JSONObject(text)''',
     '''        val text = raw.trim().removePrefix("```json").removePrefix("```").removeSuffix("```").trim()
        // Do not execute a malformed observation. Treat it as uncertainty, not a failed move.
        val o = try { JSONObject(text) } catch (_: org.json.JSONException) {
            return YarnState("unknown",-1,-1,emptyList(),emptyList())
        }''')])
# Preserve the original color names, replacing only the expensive HSV allocation.
s=vision.read_text()
start=s.index("    private fun colorOf(pixel: Int): String {")
end=s.index("    private fun colorNear(",start)
s=s[:start]+"    private fun colorOf(pixel: Int): String = PuzzleColors.classify(pixel)\n\n"+s[end:]
s=s.replace("import android.graphics.Color\n","")
vision.write_text(s)

# Keep semantic evidence indexed per scope and rebuild only after an actual write.
store=base/"agent/ExperienceStore.kt"
s=store.read_text()
s=s.replace("    private var inserts = 0","""    private var inserts = 0
    private var yarnDirty=true
    private val yarnExact=HashMap<Pair<String,String>,LongArray>()
    private val yarnGeneral=HashMap<String,LongArray>()""",1)
s=s.replace('            val id = db.insertOrThrow("experiences", null, values)','            val id = db.insertOrThrow("experiences", null, values)\n            yarnDirty=true',1)
s=s.replace("    private fun updateCached(id: Long, change: (Recall) -> Recall) {","    private fun updateCached(id: Long, change: (Recall) -> Recall) {\n        yarnDirty=true",1)
s=s.replace("        if (cacheScope == (game to goal)) return\n        cache.clear()","        if (cacheScope == (game to goal)) return\n        yarnDirty=true\n        cache.clear()",1)
start=s.index("    internal fun yarnEvidence(")
end=s.index("    data class Stats",start)
s=s[:start]+'''    internal fun yarnEvidence(game: String, goal: String, state: String, move: String, feature: String): YarnEvidence {
        loadScope(game, goal)
        if(yarnDirty){
            yarnExact.clear();yarnGeneral.clear()
            for(stored in cache){
                val r=stored.candidate.recall
                val m=YarnMeta.parse(r.action.stateSummary)?:continue
                val e=yarnExact.getOrPut(m.state to m.move){LongArray(3)}
                e[0]+=r.autoGood.toLong()+r.good.toLong()*3
                e[1]+=r.autoBad.toLong()
                e[2]+=r.bad.toLong()
                val g=yarnGeneral.getOrPut(m.feature){LongArray(2)}
                g[0]+=r.autoGood.toLong()+r.good.toLong()*2
                g[1]+=r.autoBad.toLong()+r.bad.toLong()*2
            }
            yarnDirty=false
        }
        val e=yarnExact[state to move]
        val g=yarnGeneral[feature]
        return YarnEvidence(e?.get(0)?:0L,e?.get(1)?:0L,g?.get(0)?:0L,g?.get(1)?:0L,e?.get(2)?:0L)
    }

'''+s[end:]
store.write_text(s)

controller=base/"agent/PlayController.kt"
edit(controller,[
    ("    private val screenReader = ScreenReader()", "    private val screenReader = ScreenReader()\n    private val yarnScanner = YarnScanner()"),
    ("private data class Transition(val id: Long, val key: String, val source: String, val action: GameAction)", "private data class Transition(val id: Long, val key: String, val source: String, val action: GameAction, val sentAt: Long)"),
    ('        steps = 0; recalledSteps = 0; recoveryCount = 0', '''        steps = 0; recalledSteps = 0; recoveryCount = 0
        SessionMonitor.reset(selected.title)
        worker.execute { yarnScanner.clear(); yarnEpisode.clear() }'''),
    ('        running = true\n        review =', '        running = true\n        SessionMonitor.start()\n        review ='),
    ('        running = false\n        transition = null', '        running = false\n        SessionMonitor.pause()\n        transition = null'),
    ('''        if (++recoveryCount >= 12) {
            pause("Paused after repeated retries: $reason")
            return
        }
        service.setStatus("Retry $recoveryCount/12 · $reason")
        main.postDelayed({ if (isCurrent(token)) observe(token) }, delay)''',
     '''        ++recoveryCount
        SessionMonitor.retry()
        if (recoveryCount >= if(sessionLimit==Long.MAX_VALUE) 40 else 15) {
            pause("Repeated errors; review diagnostics: $reason")
            return
        }
        service.setStatus("Recovery $recoveryCount · $reason")
        main.postDelayed({ if (isCurrent(token)) observe(token) }, RecoveryPace.delay(recoveryCount,delay))'''),
    ('''        service.setStatus("Watching · $steps moves · $recalledSteps recalled")''',
     '''        val power=service.getSystemService(android.os.PowerManager::class.java)
        if(power.currentThermalStatus>=android.os.PowerManager.THERMAL_STATUS_SEVERE){
            service.setStatus("Cooling down · severe device heat. Automatically checking again.")
            main.postDelayed({ if(isCurrent(token))observe(token) },10000)
            return
        }
        val battery=service.getSystemService(android.os.BatteryManager::class.java)
        val remaining=battery.getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CAPACITY)
        if(settings.protectBattery && remaining in 0..8 && !battery.isCharging){
            pause("Battery protection · charge the phone before resuming.")
            return
        }
        service.setStatus("Watching · $steps moves · $recalledSteps recalled")'''),
    ('''        transition = null // One evaluation per real transition, including retries.''',
     '''        // Keep the pending move until an outcome is resolved, including model/OCR retries.
        val age=previous?.let { SystemClock.elapsedRealtime()-it.sentAt }?:0L'''),
    ('''                val signature = ScreenFeatures.fromBitmap(frame.bitmap)''',
     '''                var resolved=false
                fun resolve(outcome:String){
                    if(previous!=null && !resolved && isCurrent(token)){
                        memory.markOutcome(previous.id,outcome,learningEnabled && game.id!="practice")
                        SessionMonitor.outcome(outcome)
                        resolved=true
                        main.post { if(isCurrent(token) && transition==previous)transition=null }
                    }
                }
                val signature = ScreenFeatures.fromBitmap(frame.bitmap)'''),
    ('''                    memory.markOutcome(previous.id, "no_change", learningEnabled)''',
     '''                    resolve("no_change")'''),
    ('''val words = if (game.id == "practice") emptyList() else screenReader.read(frame.bitmap)''',
     '''val words = if (game.id == "practice") emptyList() else screenReader.read(frame.bitmap,key)'''),
    ('''                val needAudit = previous != null && changed''',
     '''                val needAudit = previous != null && (changed && (previous.source!="memory" || stepNumber%4==0) ||
                    dynamic && stepNumber%6==0)'''),
    ('''                    if (previous != null && changed) memory.markOutcome(previous.id, "progress", false)''',
     '''                    if (previous != null && changed) resolve("progress")'''),
    ('''                    val observed = if (menuPhase != "unknown") YarnState(menuPhase,-1,-1,emptyList(),emptyList()) else {
                        if (!settings.hasModel()) {
                            main.post { if (isCurrent(token)) pause("Download a local vision model for Yarn Loop puzzles.") }
                            return@execute
                        }
                        main.post { if (isCurrent(token)) service.setStatus("Yarn: reading exposed colors, spools and slots") }
                        initializeModel()
                        if (!isCurrent(token)) return@execute
                        YarnVision.observe(model, frame, words)
                    }
                    if (!isCurrent(token)) return@execute''',
     '''                    val observed = if (menuPhase != "unknown") YarnState(menuPhase,-1,-1,emptyList(),emptyList()) else {
                        yarnScanner.observe(frame,words,key,settings.pace){
                            if(!settings.hasModel()) YarnState("unknown",-1,-1,emptyList(),emptyList())
                            else{
                                main.post { if (isCurrent(token)) service.setStatus("Yarn · analyzing board with local AI") }
                                initializeModel()
                                if(!isCurrent(token))throw CancellationException()
                                YarnVision.observe(model,frame,words)
                            }
                        }
                    }
                    if (!isCurrent(token)) return@execute
                    SessionMonitor.phase(observed.phase)'''),
    ('''                        memory.markOutcome(previous.id, outcome, learningEnabled)
                        if (learningEnabled && outcome == "progress")''',
     '''                        val settled = outcome in setOf("progress","failure") ||
                            outcome=="no_change" && age>=6500L && observed.freeBelt>0
                        if(settled)resolve(outcome)
                        else if(age>=15000L)resolve("unknown")
                        if (learningEnabled && settled && outcome == "progress")'''),
    ('''                        memory.markOutcome(previous.id, if (changed && observed.phase == "play") "progress"
                            else if (!changed) "no_change" else "unknown", learningEnabled)''',
     '''                        if(changed && observed.phase=="play")resolve("progress")
                        else if(!changed && age>=6500L && observed.phase in setOf("win","loss","menu","paused"))resolve("no_change")
                        else if(age>=15000L)resolve("unknown")'''),
    ('''                    } else if (menu != null) {''',
     '''                    } else if (previous!=null && !resolved && age<15000L && oldMeta!=null &&
                        observed.phase !in setOf("win","loss")) {
                        action=GameAction("wait",durationMs=1200,confidence=1.0,reason="Yarn · waiting for the previous spool to settle")
                        source="yarn"
                    } else if (menu != null) {'''),
    ('''                    if (previous != null) memory.markOutcome(previous.id,
                        if (menuPhase == "win") "progress" else if (menuPhase == "loss") "failure" else "unknown", learningEnabled)''',
     '''                    SessionMonitor.phase(menuPhase)
                    if(previous!=null)resolve(if(menuPhase=="win")"progress" else if(menuPhase=="loss")"failure" else "unknown")'''),
    ('''                    action = try { GameAction.parse(model.describe(jpeg, prompt)) }
                    catch (error: IllegalArgumentException) {
                        if (!isCurrent(token)) return@execute
                        GameAction.parse(model.describeJson(jpeg, prompt, ACTION_SCHEMA))
                    }''',
     '''                    val began=SystemClock.elapsedRealtime()
                    action = try {
                        try { GameAction.parse(model.describe(jpeg,prompt)) }
                        catch(error: IllegalArgumentException){
                            if(!isCurrent(token))return@execute
                            GameAction.parse(model.describeJson(jpeg,prompt,ACTION_SCHEMA))
                        }
                    }finally{SessionMonitor.inference(SystemClock.elapsedRealtime()-began)}'''),
    ('''                        memory.markOutcome(previous.id, outcome, learningEnabled)''',
     '''                        resolve(outcome)'''),
    ('''                val rejected = action.kind in setOf("tap","hold","swipe") && AdaptivePolicy.rejected(action, memories, key)
                handedOff = true''',
     '''                if(previous!=null && !resolved && (!yarnGame || age>=15000L ||
                    action.kind in setOf("tap","hold","swipe")))resolve("unknown")
                val rejected = action.kind in setOf("tap","hold","swipe") && AdaptivePolicy.rejected(action, memories, key)
                handedOff = true'''),
    ('''                    if (!isCurrent(token)) { frame.bitmap.recycle(); return@post }
                    if (rejected)''',
     '''                    if (!isCurrent(token)) { frame.bitmap.recycle(); return@post }
                    if(resolved && transition==previous)transition=null
                    if (rejected)'''),
    ('''            } catch (error: Throwable) {
                if (error !is CancellationException) main.post { if (isCurrent(token)) retry(token, explain(error), 1500) }''',
     '''            } catch (error: Throwable) {
                if (error !is CancellationException) main.post { if (isCurrent(token)) retry(token, explain(error), 1500) }'''),
    ('''            service.offerDecision { if (isCurrent(token)) perform(token, game, frame, signature, key, action, source)''',
     '''            service.offerDecision(onDiscard={if(!frame.bitmap.isRecycled)frame.bitmap.recycle()}) { if (isCurrent(token)) perform(token, game, frame, signature, key, action, source)'''),
    ('''            if (source == "memory" || (source == "yarn" && action.reason.contains("learned +") && !action.reason.contains("learned +0/-0"))) recalledSteps++''',
     '''            val recalled=source=="memory" || (source=="yarn" && action.reason.contains("learned +") && !action.reason.contains("learned +0/-0"))
            if(recalled)recalledSteps++
            SessionMonitor.move(recalled)'''),
    ('''                    val id = memory.record(game.packageName, memoryGoal(game, actionGoal), signature, action, source, key)''',
     '''                    yarnScanner.clear()
                    val id = memory.record(game.packageName, memoryGoal(game, actionGoal), signature, action, source, key)'''),
    ('''transition = Transition(id, key, source, action)''','''transition = Transition(id, key, source, action, SystemClock.elapsedRealtime())'''),
    ('''if (source == "yarn") 2500L else if (source == "menu") 1700L else if (game.id == "xp_hero") 300L else 850L)''',
     '''RecoveryPace.afterMove(settings.pace,source,game.id=="xp_hero"))''')])

# Compact, high-contrast controls. The review bitmap is released on pause/stop.
service=base/"access/PlayerService.kt"
edit(service,[
    ('    private var decision: (() -> Unit)? = null','    private var decision: (() -> Unit)? = null\n    private var decisionDiscard: (() -> Unit)? = null'),
    ('setColor(Color.rgb(23, 32, 43)); cornerRadius = dp(15).toFloat()','setColor(Color.rgb(15, 24, 38)); cornerRadius = dp(18).toFloat()'),
    ('setStroke(dp(1), Color.rgb(87, 130, 119))','setStroke(dp(1), Color.rgb(65, 112, 122))'),
    ('        setTextColor(Color.WHITE); minWidth = 0; minimumWidth = 0','''        setTextColor(Color.rgb(234,245,252)); minWidth = 0; minimumWidth = 0
        background=GradientDrawable().apply{
            setColor(if(label=="Stop")Color.rgb(106,43,58) else if(label=="Play")Color.rgb(20,101,91) else Color.rgb(36,50,70))
            cornerRadius=dp(9).toFloat()
            setStroke(dp(1),Color.rgb(67,83,104))
        }
        layoutParams=LinearLayout.LayoutParams(-1,-2)
        textSize=12f'''),
    ('GAMELEARNER 0.5  ·  drag to move','GAMELEARNER 0.6  ·  drag to move'),
    ('executeButton = miniButton("Do it") { val next = decision; clearDecision(); next?.invoke() }',
     'executeButton = miniButton("Do it") { val next = decision; decisionDiscard=null; clearDecision(); next?.invoke() }'),
    ('''        val params = WindowManager.LayoutParams(
            dp(285), WindowManager.LayoutParams.WRAP_CONTENT,''',
     '''        val compactSettings=Settings(this)
        val extraViews=(0 until column.childCount).map{column.getChildAt(it)}.filter{it!==title && it!==overlayText && it!==row}
        val compactButton=miniButton(if(compactSettings.compactControls)"Expand controls" else "Compact controls"){
            compactSettings.compactControls=!compactSettings.compactControls
            extraViews.forEach{it.visibility=if(compactSettings.compactControls)View.GONE else View.VISIBLE}
            // Find the compact toggle without keeping an Activity or window reference.
            (column.getChildAt(column.childCount-1) as? Button)?.text=
                if(compactSettings.compactControls)"Expand controls" else "Compact controls"
        }
        extraViews.forEach{it.visibility=if(compactSettings.compactControls)View.GONE else View.VISIBLE}
        column.addView(compactButton,LinearLayout.LayoutParams(-1,dp(32)))
        val params = WindowManager.LayoutParams(
            dp(285), WindowManager.LayoutParams.WRAP_CONTENT,'''),
    ('''    fun offerDecision(callback: () -> Unit) { decision = callback; executeButton?.isEnabled = true }
    fun clearDecision() { decision = null; executeButton?.isEnabled = false }''',
     '''    fun offerDecision(onDiscard: ()->Unit={}, callback: () -> Unit) {
        clearDecision()
        decision=callback;decisionDiscard=onDiscard;executeButton?.isEnabled=true
        // A reviewed suggestion must remain reachable even in compact mode.
        executeButton?.let{(it.parent as? View)?.visibility=View.VISIBLE}
    }
    fun clearDecision() {
        val discard=decisionDiscard
        decisionDiscard=null;decision=null;executeButton?.isEnabled=false
        discard?.invoke()
    }'''),
    ('''    fun hideControls() {
        overlay?.let''','''    fun hideControls() {
        clearDecision()
        overlay?.let''')])

# Dashboard, live telemetry, selectable pace, diagnostics, and theme refinement.
main=base/"MainActivity.kt"
edit(main,[
    ("import app.gamelearner.agent.ExperienceStore","import app.gamelearner.agent.ExperienceStore\nimport app.gamelearner.agent.SessionMonitor"),
    ('    private lateinit var memoryText: TextView','    private lateinit var memoryText: TextView\n    private lateinit var sessionText: TextView\n    private var nextMemoryRefresh=0L\n    private var memoryRefreshing=false'),
    ('private val backgroundColor = Color.rgb(16, 21, 29)','private val backgroundColor = Color.rgb(11, 17, 28)'),
    ('private val accent = Color.rgb(150, 242, 200)','private val accent = Color.rgb(118, 232, 212)'),
    ('private val muted = Color.rgb(165, 178, 194)','private val muted = Color.rgb(156, 177, 198)'),
    ('background = GradientDrawable().apply { setColor(Color.rgb(25, 34, 46)); cornerRadius = dp(20).toFloat() }',
     'background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(Color.rgb(26,39,57),Color.rgb(18,28,43))).apply { cornerRadius=dp(22).toFloat();setStroke(dp(1),Color.rgb(43,61,80)) }'),
    ('if (primary) accent else Color.rgb(40, 54, 71)','if (primary) accent else Color.rgb(36, 52, 72)'),
    ('GAMELEARNER  /  PREVIEW 0.5','GAMELEARNER  /  ADAPTIVE LAB 0.6'),
    ('Your phone.\\nIts next move.','Your game.\\nA smarter player.'),
    ('Local vision AI with a memory of what you teach it.','Private, on-device vision. Adaptive decisions. Continuous play.'),
    ('''        val game = section("01  Choose a game", "Each game keeps its own goal and learning memory.")''',
     '''        val live=section("Session dashboard","Live decisions and outcomes. Counters reset when a new game session is opened.")
        sessionText=text("No session started",14f,accent,true)
        live.addView(sessionText)
        live.addView(button("Start selected game",true){begin(true)})
        live.addView(button("Stop active session"){PlayerService.instance?.stopPlaying()})
        live.addView(button("Copy diagnostics"){
            val report="GameLearner 0.6\\nDevice: ${Build.MODEL} / Android ${Build.VERSION.SDK_INT}\\n"+
                "Game: ${selected().packageName}\\nModel: ${settings.modelLabel}\\nGPU: ${settings.useGpu}\\n"+
                "Controls: ${PlayerService.instance!=null}\\nStatus: ${PlayerService.status}\\n"+
                SessionMonitor.snapshot.summary()+"\\nMemory: "+memoryCount
            getSystemService(android.content.ClipboardManager::class.java).setPrimaryClip(
                android.content.ClipData.newPlainText("GameLearner diagnostics",report))
            toast("Diagnostics copied. No screenshots or model files included.")
        })
        val game = section("01  Choose a game", "Each game keeps its own goal and learning memory.")'''),
    ('''        play.addView(toggle("Learn automatically", settings.autoLearning) { settings.autoLearning = it })''',
     '''        play.addView(toggle("Learn automatically", settings.autoLearning) { settings.autoLearning = it })
        play.addView(toggle("Protect battery below 8%",settings.protectBattery){settings.protectBattery=it})
        play.addView(toggle("Start with compact controls",settings.compactControls){settings.compactControls=it})
        play.addView(text("Performance profile",13f,accent,true))
        val pace=Spinner(this)
        pace.adapter=ArrayAdapter(this,android.R.layout.simple_spinner_dropdown_item,
            listOf("Balanced · fast vision + AI","Fast · shorter waits","Careful · AI first + longer waits"))
        pace.setSelection(settings.pace)
        pace.onItemSelectedListener=object:AdapterView.OnItemSelectedListener{
            override fun onNothingSelected(parent:AdapterView<*>?){}
            override fun onItemSelected(parent:AdapterView<*>?,view:View?,pos:Int,id:Long){settings.pace=pos}
        }
        play.addView(pace)
        play.addView(text("Device heat protection is automatic. Fast vision is used only when the known Yarn layout can be verified.",12f,muted))'''),
    ('About adaptive preview 0.5','About Adaptive Lab 0.6'),
    ('        statusText.text = PlayerService.status','        statusText.text = PlayerService.status\n        sessionText.text=SessionMonitor.snapshot.summary()'),
    ('''        if (lastMemoryGame != pkg) {
            lastMemoryGame = pkg
            worker.execute {
                val stats = ExperienceStore(this).use { it.stats(pkg) }
                val summary = "${stats.states} saved states · ${stats.positive} auto-positive · ${stats.negative} auto-negative"
                runOnUiThread { if (!isDestroyed && lastMemoryGame == pkg) { memoryCount = summary; memoryText.text = summary } }
            }
        }''',
     '''        val now=android.os.SystemClock.elapsedRealtime()
        if (!memoryRefreshing && (lastMemoryGame != pkg || now>=nextMemoryRefresh)) {
            lastMemoryGame=pkg;memoryRefreshing=true;nextMemoryRefresh=now+6000L
            worker.execute {
                val summary=runCatching{
                    val stats=ExperienceStore(this).use { it.stats(pkg) }
                    "${stats.states} saved states · ${stats.positive} positive · ${stats.negative} negative"
                }.getOrElse{"Memory statistics unavailable"}
                runOnUiThread{
                    memoryRefreshing=false
                    if(!isDestroyed && selected().packageName==pkg){memoryCount=summary;memoryText.text=summary}
                    else nextMemoryRefresh=0L
                }
            }
        }''')])
theme=root/"app/src/main/res/values/strings.xml"
theme.write_text(theme.read_text().replace("#96F2C8","#76E8D4").replace("#10151D","#0B111C"))
(root/"app/src/main/res/drawable/ic_launcher.xml").write_text((v/"ic_launcher.xml").read_text())

edit(root/"app/src/test/java/app/gamelearner/agent/YarnPolicyTest.kt", [
    ('assertEquals("blocked",FreeMenuPolicy.phase(listOf("Level Complete","Watch Ad")))','assertEquals("win",FreeMenuPolicy.phase(listOf("Level Complete","Watch Ad")))')])
