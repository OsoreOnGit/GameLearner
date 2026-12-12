package app.gamelearner.agent

import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

/** Pure, allocation-light color classification and exterior connectivity. */
internal object PuzzleColors {
    val chromatic = setOf("red","orange","yellow","green","cyan","blue","purple","pink")
    fun saturation(p: Int): Double {
        val r=(p shr 16) and 255; val g=(p shr 8) and 255; val b=p and 255
        val hi=max(r,max(g,b)); val lo=min(r,min(g,b))
        return if(hi==0) 0.0 else (hi-lo).toDouble()/hi
    }
    fun distance(a: Int,b: Int): Int = abs(((a shr 16) and 255)-((b shr 16) and 255))+
        abs(((a shr 8) and 255)-((b shr 8) and 255))+abs((a and 255)-(b and 255))
    fun classify(p: Int): String {
        val r=(p shr 16) and 255; val g=(p shr 8) and 255; val b=p and 255
        val hi=max(r,max(g,b)); val lo=min(r,min(g,b)); val d=hi-lo
        if(hi<44) return "black"
        if(d.toDouble()/hi<.19) return if(hi>198) "white" else "gray"
        val hue=(when(hi){r->(g-b).toDouble()/d;g->2.0+(b-r).toDouble()/d;else->4.0+(r-g).toDouble()/d}*60+360)%360
        return when {
            hue<13 || hue>=348 -> "red"
            hue<43 -> if(hi<145) "brown" else "orange"
            hue<68 -> "yellow"
            hue<163 -> "green"
            hue<197 -> "cyan"
            hue<255 -> "blue"
            hue<292 -> "purple"
            else -> "pink"
        }
    }
}

/**
 * A cell is empty only if classified as background. Starting from all four
 * edges, traverse exterior empty cells and cells of the requested color.
 * Other yarn and unknown cells block traversal; buried islands are not counted.
 * Counts are sampled pixels/cells, NOT calibrated stitch counts.
 */
internal class EdgeGrid(private val width: Int, private val height: Int, private val cells: List<String>) {
    init { require(width in 1..128 && height in 1..128 && cells.size==width*height) }
    fun exposed(color: String): Int {
        if(color !in PuzzleColors.chromatic) return 0
        val seen=BooleanArray(cells.size); val queue=IntArray(cells.size)
        var first=0; var last=0; var count=0
        fun push(x: Int,y: Int) {
            if(x !in 0 until width || y !in 0 until height) return
            val i=y*width+x
            if(seen[i] || (cells[i]!="empty" && cells[i]!=color)) return
            seen[i]=true; queue[last++]=i
        }
        for(x in 0 until width){push(x,0);push(x,height-1)}
        for(y in 0 until height){push(0,y);push(width-1,y)}
        while(first<last){
            val i=queue[first++]; val x=i%width; val y=i/width
            if(cells[i]==color)count++
            push(x-1,y);push(x+1,y);push(x,y-1);push(x,y+1)
        }
        return count
    }
    fun colorful(): Int = cells.count { it in PuzzleColors.chromatic }
    fun key(): String = cells.chunked(width).filterIndexed { i,_ -> i%4==0 }
        .flatMap { row -> row.filterIndexed { i,_ -> i%4==0 } }
        .joinToString(",").hashCode().toUInt().toString(16)
}

/** A backoff that continues an unlimited session without an error/retry storm. */
internal object RecoveryPace {
    fun delay(failures: Int, requested: Long): Long =
        maxOf(requested, (650L shl (failures-1).coerceIn(0,4))).coerceIn(350L,12000L)
    fun afterMove(pace: Int, source: String, dynamic: Boolean): Long = when {
        source=="menu" -> 1700L
        source=="yarn" -> when(pace){1->1800L;2->3300L;else->2500L}
        dynamic -> when(pace){1->220L;2->650L;else->300L}
        else -> when(pace){1->650L;2->1400L;else->850L}
    }
}
