package app.gamelearner.agent

import android.graphics.Bitmap
import android.os.SystemClock
import app.gamelearner.access.GameFrame
import kotlin.math.abs

/**
 * Conservative fast path for the observed Combo Game portrait layout.
 * A visible belt counter anchors the geometry. A real OCR number, saturated
 * spool color, reachable edge color, and free capacity are required.
 * Unknown layouts, neutral colors, links and uncertain slots fall back to vision.
 */
internal object YarnFastScanner {
    private val rackX = listOf(16,30,43,57,70)
    private val frontX = listOf(34,50,66)
    private val ratio = Regex("^([0-9]{1,2})\\s*/\\s*([0-9]{1,2})$")
    private fun sample(b: Bitmap,x: Double,y: Double): Int =
        b.getPixel((x*b.width/100).toInt().coerceIn(0,b.width-1),(y*b.height/100).toInt().coerceIn(0,b.height-1))
    private fun saturated(p: Int): Boolean = PuzzleColors.saturation(p)>.32 && ((p shr 16) and 255)+((p shr 8) and 255)+(p and 255)>110
    private fun spoolColor(b: Bitmap,x: Int,y: Int): String? {
        val votes=mutableMapOf<String,Int>()
        for(dy in -1..4) for(dx in -3..3){
            val p=sample(b,(x+dx).toDouble(),(y+dy).toDouble())
            if(!saturated(p))continue
            val c=PuzzleColors.classify(p)
            if(c in PuzzleColors.chromatic)votes[c]=(votes[c]?:0)+1
        }
        val top=votes.maxByOrNull{it.value}?:return null
        return top.key.takeIf { top.value>=12 && top.value*100>=votes.values.sum()*67 }
    }
    private fun background(b: Bitmap): Int? {
        val samples=listOf(4.0,94.0,96.0).flatMap{x->listOf(61.0,68.0,75.0).map{y->sample(b,x,y)}}
        val best=samples.minByOrNull { c->samples.sumOf{PuzzleColors.distance(c,it)} }?:return null
        return best.takeIf { PuzzleColors.saturation(it)<.24 && ((it shr 16) and 255) in 35..125 &&
            samples.count{p->PuzzleColors.distance(it,p)<36}>=5 }
    }
    fun grid(b: Bitmap,box: List<Int>): EdgeGrid? {
        if(box.size!=4 || box.any{it !in 0..100} || box[2]-box[0]<12 || box[3]-box[1]<12) return null
        val bg=background(b)?:return null
        val cells=ArrayList<String>(48*36)
        for(j in 0 until 36) for(i in 0 until 48){
            val p=sample(b,box[0]+(box[2]-box[0])*(i+.5)/48,box[1]+(box[3]-box[1])*(j+.5)/36)
            cells+=if(PuzzleColors.distance(bg,p)<31) "empty"
                else if(saturated(p))PuzzleColors.classify(p) else "unknown"
        }
        return EdgeGrid(48,36,cells)
    }
    private fun emptyRack(b: Bitmap,x: Int,y: Double,bg: Int): Boolean {
        val pixels=(-3..3).flatMap{dx->(1..4).map{dy->sample(b,(x+dx).toDouble(),y+dy)}}
        val mid=pixels[pixels.size/2]
        return pixels.count{PuzzleColors.distance(it,mid)<22}>=25 &&
            pixels.all{PuzzleColors.saturation(it)<.24 && PuzzleColors.distance(it,bg)<85} &&
            // An empty slot has a darker inset border; plain surrounding background does not qualify.
            listOf(-5.0,5.0).any{dx->PuzzleColors.distance(mid,sample(b,x+dx,y+2.5))>=12}
    }
    private fun possibleLink(b: Bitmap,x: Int,y: Int,rack: Boolean): Boolean {
        // Look only in inter-spool gaps. Any saturated connector is a reason to
        // defer to the vision model, not to guess how many spools launch together.
        for(sign in listOf(-1,1)){
            val pixels=(5..8).flatMap{dx->(0..2).map{dy->sample(b,(x+sign*dx).toDouble(),y+dy+.5)}}
            if(pixels.count(::saturated)>=8)return true
        }
        if(!rack){
            val pixels=(-5..5).flatMap{dx->(5..7).map{dy->sample(b,(x+dx).toDouble(),(y+dy).toDouble())}}
            if(pixels.count(::saturated)>=10)return true
        }
        return false
    }
    fun observe(b: Bitmap,words: List<ScreenWord>): YarnState? {
        if(b.width.toDouble()/b.height !in .40.. .55 || FreeMenuPolicy.phase(words.map{it.text})!="unknown")return null
        val belts=words.mapNotNull{w->
            val m=ratio.matchEntire(w.text.trim())?:return@mapNotNull null
            val n=m.groupValues[1].toInt();val total=m.groupValues[2].toInt()
            if(w.x !in 4..20 || w.y !in 47..65 || total !in 3..8 || n!=total)return@mapNotNull null
            Triple(w,n,total)
        }.distinctBy{it.first.x/3 to it.first.y/3}
        val belt=belts.singleOrNull()?:return null
        val y=belt.first.y
        if((0..5).count{PuzzleColors.classify(sample(b,belt.first.x+it-2.5,y+1.3)) in setOf("blue","cyan")}<2)return null
        val bg=background(b)?:return null
        val box=listOf(17,(y-39).coerceAtLeast(8),83,y-7)
        val board=grid(b,box)?:return null
        if(board.colorful()<200)return null
        val rackY=y+8.8
        val frontY=y+17.3
        if(frontY>84)return null
        val numberWords=words.filter { it.text.trim().matches(Regex("^[0-9]{1,3}$")) }.distinctBy { Triple(it.text,it.x/2,it.y/2) }
        fun number(x: Int, yy: Double): ScreenWord? = numberWords.filter { abs(it.x-x)<=5 && abs(it.y-yy)<=2.7 }
            .minByOrNull { abs(it.x-x)+abs(it.y-yy) }
        // Count only visually confirmed empty slots. Unreadable slots count as occupied.
        val free=rackX.count{x->number(x,rackY)==null && emptyRack(b,x,rackY,bg)}
        val exposed=PuzzleColors.chromatic.associateWith { board.exposed(it) }
        val moves=ArrayList<YarnMove>()
        for((xs,yy,rack) in listOf(Triple(rackX,rackY,true),Triple(frontX,frontY,false))){
            for(x in xs){
                val w=number(x,yy)?:continue
                val cap=w.text.toIntOrNull()?:continue
                if(cap !in 1..999 || possibleLink(b,w.x,w.y,rack))continue
                val c=spoolColor(b,w.x,w.y)?:continue
                val count=exposed[c]?:0
                if(count<12)continue
                // Sample density is approximate. Never treat it as an exact capacity read.
                val reach=(count*.28).toInt().coerceIn(1,cap)
                if(!rack && free<2)continue
                moves+=YarnMove(w.x,w.y,c,cap,reach,rack,1)
            }
        }
        if(moves.isEmpty())return null
        return YarnState("play",free,belt.second,box,moves,board.key())
    }
}

/** Exact-screen cache only; invalidate after every executed gesture. */
internal class YarnScanner {
    private var cacheKey=""
    private var cached: YarnState?=null
    private var cachedAt=0L
    fun clear(){cacheKey="";cached=null;cachedAt=0}
    fun observe(frame: GameFrame,words: List<ScreenWord>,key: String,pace: Int,
                modelRead: ()->YarnState): YarnState {
        if(pace!=2){
            YarnFastScanner.observe(frame.bitmap,words)?.let{
                SessionMonitor.fastScan()
                return it
            }
        }
        val wordKey=words.map{"${it.text}@${it.x},${it.y}"}.sorted().joinToString(";").hashCode()
        val k="$key:$wordKey"
        val now=SystemClock.elapsedRealtime()
        val previous=cached
        if(previous!=null && cacheKey==k && now-cachedAt<6500){
            SessionMonitor.cacheHit()
            return previous
        }
        val begin=SystemClock.elapsedRealtime()
        val result=try{modelRead()}finally{SessionMonitor.inference(SystemClock.elapsedRealtime()-begin)}
        val enriched=if(result.phase=="play" && result.board.size==4){
            val board=YarnFastScanner.grid(frame.bitmap,result.board)
            result.copy(boardKey=board?.key().orEmpty())
        }else result
        cacheKey=k;cached=enriched;cachedAt=SystemClock.elapsedRealtime()
        return enriched
    }
}
