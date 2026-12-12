package app.gamelearner.agent

/** Outcome-aware audit scheduling; never bypasses the existing visual and touch guards. */
internal data class StrategyEvidence(val good:Int=0,val bad:Int=0,val uncertain:Int=0) {
    val assessed:Int get()=good+bad
    val rate:Double? get()=if(assessed==0)null else good.toDouble()/assessed
}
internal object StrategyPolicy {
    fun auditInterval(e:StrategyEvidence,dynamic:Boolean):Int {
        if(e.bad>=2 && e.bad*3>=e.assessed)return 1
        if(e.assessed<4 || e.uncertain>e.assessed)return 2
        if(e.rate!!<.75)return 2
        return if(dynamic)4 else 6
    }
    fun shouldAudit(source:String,changed:Boolean,dynamic:Boolean,step:Int,e:StrategyEvidence,adaptive:Boolean):Boolean {
        if(source=="memory"){
            val every=if(adaptive)auditInterval(e,dynamic) else if(dynamic)6 else 4
            return (changed||dynamic) && step%every==0
        }
        return changed || dynamic && step%6==0
    }
    fun assessedOutcome(label:String,changed:Boolean,dynamic:Boolean,source:String,ageMs:Long):String {
        if(!changed && !dynamic && ageMs<1600L)return "unknown"
        // Only a fresh model audit may credit a recalled move, and only on a static game
        // with visible change. Motion alone in a real-time game is not progress.
        if(source=="memory" && label=="progress" && changed && !dynamic)return "progress"
        return AdaptivePolicy.outcome(label,changed,dynamic,source)
    }
}
