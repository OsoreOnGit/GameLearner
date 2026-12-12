package app.gamelearner.agent

import kotlin.math.roundToInt

internal data class YarnMove(val x: Int, val y: Int, val color: String, val capacity: Int,
    val reachable: Int, val rack: Boolean, val linked: Int) {
    val id: String get() = "${x / 4}_${y / 4}_${color}_${capacity}_${if (rack) 1 else 0}_$linked"
    fun feature(free: Int): String =
        "${if (rack) "rack" else "queue"}_${if (reachable >= capacity) "full" else if (reachable > 0) "partial" else "zero"}_${if (free <= 1) "tight" else "room"}_$linked"
}

internal data class YarnState(val phase: String, val freeRack: Int, val freeBelt: Int,
    val board: List<Int>, val moves: List<YarnMove>) {
    val fingerprint: String get() = (listOf(phase, freeRack.toString(), freeBelt.toString()) +
        board.map { (it / 3).toString() } + moves.sortedBy { it.id }.map { it.id + "_" + (it.reachable / 5) })
        .joinToString(":").hashCode().toUInt().toString(16)
}

internal data class YarnEvidence(val exactGood: Long = 0, val exactBad: Long = 0,
    val generalGood: Long = 0, val generalBad: Long = 0, val humanBad: Long = 0) {
    val adjustment: Double get() {
        val exact = (exactGood - 2.0 * exactBad) / (exactGood + exactBad + 1.0)
        val general = (generalGood - 1.5 * generalBad) / (generalGood + generalBad + 5.0)
        return 80.0 * exact + 25.0 * general
    }
}

internal data class YarnMeta(val state: String, val move: String, val feature: String,
    val color: String, val capacity: Int, val free: Int, val area: Int, val board: List<Int>) {
    fun encode(): String = listOf("Y5", state, move, feature, color, capacity, free, area,
        board.joinToString(",")).joinToString("|")
    companion object {
        fun parse(text: String): YarnMeta? = runCatching {
            val a = text.split("|")
            require(a.size == 9 && a[0] == "Y5")
            val b = a[8].split(",").map { it.toInt() }
            require(b.size == 4 && b.all { it in 0..100 } && b[0] < b[2] && b[1] < b[3])
            YarnMeta(a[1], a[2], a[3], a[4], a[5].toInt(), a[6].toInt(), a[7].toInt(), b)
        }.getOrNull()
    }
}

/** Deterministic move ranking. The model describes candidates; it does not select the tap. */
internal object YarnPolicy {
    fun choose(s: YarnState, evidence: (YarnMove) -> YarnEvidence): YarnMove? {
        if (s.phase != "play" || s.freeRack !in 0..12 || s.freeBelt !in 1..12) return null
        return s.moves.asSequence().filter { m ->
            m.capacity > 0 && m.reachable > 0 && m.linked in 1..3 &&
                m.linked <= s.freeBelt &&
                // An incomplete new spool consumes a rack slot. Reserve room for linked spools.
                // Linked colors/capacities are not known, so reserve for every linked member.
                (if (m.linked > 1) m.linked - (if (m.rack) 1 else 0)
                 else if (m.reachable >= m.capacity || m.rack) 0 else 1) <= s.freeRack
        }.map { m -> m to evidence(m) }
            .filter { (_, e) -> e.humanBad == 0L && !(e.exactBad >= 2 && e.exactBad > e.exactGood) }
            .maxByOrNull { (m, e) ->
                val fraction = minOf(1.0, m.reachable.toDouble() / m.capacity)
                (if (m.rack) 32.0 else 0.0) +
                    (if (m.reachable >= m.capacity) 48.0 else 0.0) +
                    35.0 * fraction + minOf(20, m.reachable) * .5 -
                    (if (!m.rack && m.reachable < m.capacity) 18.0 / maxOf(1, s.freeRack) else 0.0) -
                    10.0 * (m.linked - 1) + e.adjustment
            }?.first
    }

    /** Don't equate animation or a changed queue with collected stitches. */
    fun outcome(before: YarnMeta, after: YarnState, colorArea: Int, screenChanged: Boolean): String =
        when {
            after.phase == "win" -> "progress"
            after.phase == "loss" -> "failure"
            after.phase != "play" -> "unknown"
            before.area >= 0 && colorArea >= 0 && before.area - colorArea >= 4 && screenChanged -> "progress"
            after.fingerprint == before.state && !screenChanged -> "no_change"
            else -> "unknown"
        }
}

internal object FreeMenuPolicy {
    fun normalize(s: String) = s.lowercase().replace(Regex("[^a-z0-9 ]"), " ").replace(Regex(" +"), " ").trim()
    fun phase(lines: List<String>): String {
        val t = lines.map(::normalize).joinToString(" | ")
        return when {
            Regex("\\b(purchase|subscribe|subscription|watch ad|watch video|rewarded ad|buy now|shop)\\b").containsMatchIn(t) -> "blocked"
            Regex("\\b(level failed|level lost|out of space|game over|you lost|defeat|failed)\\b").containsMatchIn(t) -> "loss"
            Regex("\\b(level complete|level completed|level cleared|you win|you won|victory|well done|congratulations)\\b").containsMatchIn(t) -> "win"
            Regex("\\b(paused|game paused)\\b").containsMatchIn(t) -> "paused"
            else -> "unknown"
        }
    }
    fun accepts(phase: String, label: String): Boolean {
        val n = normalize(label)
        return when (phase) {
            "loss" -> n in setOf("retry", "try again", "restart", "restart level", "retry level", "play again")
            "win" -> n in setOf("next", "next level", "continue", "play next", "claim", "collect")
            "menu" -> n in setOf("play", "start", "start level", "play level") || Regex("^(play|start|level) [0-9]{1,5}$").matches(n)
            "paused" -> n in setOf("resume", "continue", "resume game")
            else -> false
        }
    }
    fun risky(label: String): Boolean = Regex("\\b(ad|ads|watch|video|buy|purchase|coins?|gems?|diamonds?|premium|subscribe|offer|shop|pay|usd|cad)\\b").containsMatchIn(normalize(label)) ||
        label.contains('$') || label.contains('+') || label.contains('€') || label.contains('£')
}
