package app.gamelearner.agent

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import java.util.UUID

/** Separate local telemetry. Reusable experiences stay in the original database. */
internal class LearningLab(context:Context):SQLiteOpenHelper(context.applicationContext,"learning_lab.db",null,1){
    private var writes=0
    init { setWriteAheadLoggingEnabled(true) }
    override fun onCreate(db:SQLiteDatabase){
        db.execSQL("CREATE TABLE sessions (id TEXT PRIMARY KEY, game TEXT NOT NULL, goal TEXT NOT NULL, title TEXT NOT NULL, started INTEGER NOT NULL, ended INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'running', learning INTEGER NOT NULL)")
        db.execSQL("CREATE INDEX session_game ON sessions(game,started)")
        db.execSQL("CREATE TABLE attempts (id TEXT PRIMARY KEY, session TEXT NOT NULL, game TEXT NOT NULL, goal TEXT NOT NULL, time INTEGER NOT NULL, source TEXT NOT NULL, kind TEXT NOT NULL, reason TEXT NOT NULL, confidence REAL NOT NULL, outcome TEXT NOT NULL DEFAULT 'pending', elapsed INTEGER NOT NULL DEFAULT 0, experience INTEGER NOT NULL DEFAULT 0)")
        db.execSQL("CREATE INDEX attempt_scope ON attempts(game,goal,time)")
        db.execSQL("CREATE INDEX attempt_session ON attempts(session,time)")
    }
    override fun onUpgrade(db:SQLiteDatabase,oldVersion:Int,newVersion:Int){error("Unsupported Learning Lab database upgrade")}
    fun begin(id:String,game:String,goal:String,title:String,learning:Boolean){
        val db=writableDatabase
        db.beginTransaction()
        try{
            // Recover previous process death without counting unfinished actions as failures.
            db.execSQL("UPDATE attempts SET outcome='interrupted' WHERE outcome='pending' AND session IN (SELECT id FROM sessions WHERE ended=0)")
            db.execSQL("UPDATE sessions SET ended=?, status='interrupted' WHERE ended=0",arrayOf(System.currentTimeMillis()))
            db.insertOrThrow("sessions",null,ContentValues().apply{
                put("id",id);put("game",game);put("goal",goal);put("title",title.take(100))
                put("started",System.currentTimeMillis());put("learning",if(learning)1 else 0)
            })
            trimAttempts(db,game)
            db.execSQL("DELETE FROM sessions WHERE game=? AND id NOT IN (SELECT id FROM sessions WHERE game=? ORDER BY started DESC,rowid DESC LIMIT 250)",arrayOf(game,game))
            db.execSQL("DELETE FROM attempts WHERE game=? AND session NOT IN (SELECT id FROM sessions)",arrayOf(game))
            db.setTransactionSuccessful()
        }finally{db.endTransaction()}
    }
    private fun trimAttempts(db:SQLiteDatabase,game:String){
        db.execSQL("DELETE FROM attempts WHERE game=? AND outcome<>'pending' AND id NOT IN (SELECT id FROM attempts WHERE game=? ORDER BY time DESC,rowid DESC LIMIT 20000)",arrayOf(game,game))
    }
    fun end(id:String,status:String){
        val db=writableDatabase;db.beginTransaction()
        try{
            db.execSQL("UPDATE attempts SET outcome='interrupted' WHERE session=? AND outcome='pending'",arrayOf(id))
            db.execSQL("UPDATE sessions SET ended=?, status=? WHERE id=? AND ended=0",arrayOf<Any>(System.currentTimeMillis(),status.take(180),id))
            db.setTransactionSuccessful()
        }finally{db.endTransaction()}
    }
    fun move(id:String,session:String,game:String,goal:String,source:String,action:GameAction,experience:Long){
        if(session.isBlank())return
        val db=writableDatabase
        db.insertOrThrow("attempts",null,ContentValues().apply{
            put("id",id);put("session",session);put("game",game);put("goal",goal)
            put("time",System.currentTimeMillis());put("source",source.take(32));put("kind",action.kind)
            put("reason",action.reason.take(220));put("confidence",action.confidence.coerceIn(0.0,1.0))
            put("experience",experience)
        })
        if(++writes%100==0)trimAttempts(db,game)
    }
    fun outcome(id:String,outcome:String,elapsed:Long){
        if(id.isBlank()||outcome !in setOf("progress","failure","no_change","unknown"))return
        writableDatabase.update("attempts",ContentValues().apply{
            put("outcome",outcome);put("elapsed",elapsed.coerceAtLeast(0))
        },"id=? AND outcome='pending'",arrayOf(id))
    }
    fun evidence(game:String,goal:String,source:String):StrategyEvidence{
        var good=0;var bad=0;var unknown=0
        readableDatabase.rawQuery("SELECT outcome FROM attempts WHERE game=? AND goal=? AND source=? AND outcome NOT IN ('pending','interrupted') ORDER BY time DESC,rowid DESC LIMIT 40",arrayOf(game,goal,source)).use{c->
            while(c.moveToNext())when(c.getString(0)){
                "progress"->good++
                "failure","no_change"->bad++
                else->unknown++
            }
        }
        return StrategyEvidence(good,bad,unknown)
    }
    data class Report(val sessions:Int,val moves:Int,val good:Int,val bad:Int,val unknown:Int,val sources:List<String>,val recent:List<String>,val runs:List<String>)
    fun report(game:String):Report{
        var sessions=0;var moves=0;var good=0;var bad=0;var unknown=0
        val sources=mutableListOf<String>();val recent=mutableListOf<String>();val runs=mutableListOf<String>()
        val db=readableDatabase
        db.rawQuery("SELECT COUNT(*) FROM sessions WHERE game=?",arrayOf(game)).use{if(it.moveToFirst())sessions=it.getInt(0)}
        db.rawQuery("SELECT source,COUNT(*),SUM(CASE WHEN outcome='progress' THEN 1 ELSE 0 END),SUM(CASE WHEN outcome IN ('failure','no_change') THEN 1 ELSE 0 END) FROM attempts WHERE game=? GROUP BY source ORDER BY COUNT(*) DESC",arrayOf(game)).use{c->
            while(c.moveToNext()){
                val n=c.getInt(1);val g=c.getInt(2);val b=c.getInt(3)
                moves+=n;good+=g;bad+=b;unknown+=n-g-b
                sources+="${c.getString(0)}: $n moves · $g progress · $b negative"
            }
        }
        val fmt=java.text.SimpleDateFormat("MMM d, HH:mm",java.util.Locale.getDefault())
        db.rawQuery("SELECT time,source,kind,reason,outcome,elapsed FROM attempts WHERE game=? ORDER BY time DESC,rowid DESC LIMIT 30",arrayOf(game)).use{c->
            while(c.moveToNext())recent+="${fmt.format(java.util.Date(c.getLong(0)))} · ${c.getString(1)} / ${c.getString(2)}\n${c.getString(3)}\n${c.getString(4)} · ${c.getLong(5)/1000.0}s"
        }
        db.rawQuery("SELECT started,ended,status,learning FROM sessions WHERE game=? ORDER BY started DESC LIMIT 12",arrayOf(game)).use{c->
            while(c.moveToNext()){
                val end=c.getLong(1);val mins=(if(end==0L)System.currentTimeMillis()-c.getLong(0) else end-c.getLong(0)).coerceAtLeast(0)/60000
                runs+="${fmt.format(java.util.Date(c.getLong(0)))} · ${mins} min · ${if(c.getInt(3)==1)"learning on" else "learning off"}\n${c.getString(2)}"
            }
        }
        return Report(sessions,moves,good,bad,unknown,sources,recent,runs)
    }
    companion object{fun newId():String=UUID.randomUUID().toString()}
}
