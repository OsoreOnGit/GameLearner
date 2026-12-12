package app.gamelearner.agent

import android.os.SystemClock

/** In-memory session metrics. Persistent experience rows remain in SQLite. */
internal data class SessionSnapshot(
    val game: String="",val began: Long=0,val running:Boolean=false,val stopped:Long=0,
    val moves:Int=0,val recalls:Int=0,val fast:Int=0,val model:Int=0,val cached:Int=0,
    val modelMs:Long=0,val progress:Int=0,val failures:Int=0,val noChange:Int=0,
    val unknown:Int=0,val retries:Int=0,val wins:Int=0,val losses:Int=0,val phase:String=""
){
    fun duration():String {
        val seconds=if(began==0L)0L else ((if(running)SystemClock.elapsedRealtime() else stopped)-began).coerceAtLeast(0)/1000
        return "%02d:%02d:%02d".format(seconds/3600,seconds/60%60,seconds%60)
    }
    fun summary():String = if(game.isBlank()) "No session started" else
        "$game  •  ${if(running) "RUNNING" else "PAUSED"}\n${duration()}  •  $moves moves  •  $recalls recalled\n" +
        "$wins wins  /  $losses losses  •  $progress progress\n" +
        "$fast fast scans  •  $cached cached  •  $model AI calls\n" +
        "AI mean: ${if(model==0) "—" else "${modelMs/model} ms"}  •  $retries retries\n"+
        "$failures failures  •  $noChange no change  •  $unknown uncertain"
}
internal object SessionMonitor {
    @Volatile var snapshot=SessionSnapshot()
        private set
    @Synchronized fun reset(game:String){snapshot=SessionSnapshot(game=game)}
    @Synchronized fun start(){val s=snapshot;val now=SystemClock.elapsedRealtime()
        snapshot=s.copy(running=true,began=if(s.began==0L)now else s.began+(now-s.stopped).coerceAtLeast(0),stopped=0)}
    @Synchronized fun pause(){if(snapshot.running)snapshot=snapshot.copy(running=false,stopped=SystemClock.elapsedRealtime())}
    @Synchronized fun move(recalled:Boolean){snapshot=snapshot.copy(moves=snapshot.moves+1,recalls=snapshot.recalls+if(recalled)1 else 0)}
    @Synchronized fun fastScan(){snapshot=snapshot.copy(fast=snapshot.fast+1)}
    @Synchronized fun cacheHit(){snapshot=snapshot.copy(cached=snapshot.cached+1)}
    @Synchronized fun inference(ms:Long){snapshot=snapshot.copy(model=snapshot.model+1,modelMs=snapshot.modelMs+ms.coerceAtLeast(0))}
    @Synchronized fun retry(){snapshot=snapshot.copy(retries=snapshot.retries+1)}
    @Synchronized fun phase(phase:String){
        // Repeated observations of the same terminal screen count only once.
        val s=snapshot
        if(phase !in setOf("win","loss","play","menu","paused") || phase==s.phase)return
        snapshot=s.copy(phase=phase,wins=s.wins+if(phase=="win")1 else 0,losses=s.losses+if(phase=="loss")1 else 0)
    }
    @Synchronized fun outcome(outcome:String){
        val s=snapshot
        snapshot=when(outcome){
            "progress"->s.copy(progress=s.progress+1)
            "failure"->s.copy(failures=s.failures+1)
            "no_change"->s.copy(noChange=s.noChange+1)
            else->s.copy(unknown=s.unknown+1)
        }
    }
}
