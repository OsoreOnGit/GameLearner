package app.gamelearner.agent

import org.junit.Assert.*
import org.junit.Test

class StrategyPolicyTest {
    @Test fun limitedEvidenceAuditsOften(){
        assertEquals(2,StrategyPolicy.auditInterval(StrategyEvidence(),false))
    }
    @Test fun repeatedlyBadRecallIsAuditedEveryTime(){
        assertEquals(1,StrategyPolicy.auditInterval(StrategyEvidence(2,3,0),false))
        assertTrue(StrategyPolicy.shouldAudit("memory",true,false,7,StrategyEvidence(2,3),true))
    }
    @Test fun reliableRecallCanReduceInference(){
        assertEquals(6,StrategyPolicy.auditInterval(StrategyEvidence(20,1),false))
        assertEquals(4,StrategyPolicy.auditInterval(StrategyEvidence(20,1),true))
        assertFalse(StrategyPolicy.shouldAudit("memory",true,false,7,StrategyEvidence(20,1),true))
    }
    @Test fun uncertainOutcomesNeverCountAsSuccess(){
        assertNull(StrategyEvidence(0,0,30).rate)
        assertEquals("unknown",StrategyPolicy.assessedOutcome("unknown",true,true,"memory",3000))
    }
    @Test fun noChangeNeedsTimeToSettle(){
        assertEquals("unknown",StrategyPolicy.assessedOutcome("no_change",false,false,"model",400))
        assertEquals("no_change",StrategyPolicy.assessedOutcome("no_change",false,false,"model",2000))
    }
    @Test fun auditedStaticRecallCanLearnButAnimationCannot(){
        assertEquals("progress",StrategyPolicy.assessedOutcome("progress",true,false,"memory",2000))
        assertEquals("unknown",StrategyPolicy.assessedOutcome("progress",true,true,"memory",2000))
    }
    @Test fun newModelDecisionsAreAuditedOnChangedScreens(){
        assertTrue(StrategyPolicy.shouldAudit("model",true,false,1,StrategyEvidence(),true))
    }
    @Test fun repeatedTouchExpiresButStillProtectsTheMatchingScene(){
        var now=0L
        val guard=RepeatGuard(now={now})
        val key=VisualKey.encode(IntArray(32*32){0xff345678.toInt()})
        val other=VisualKey.encode(IntArray(32*32){0xffabcdef.toInt()})
        val tap=GameAction("tap",listOf(TouchPoint(.5f,.5f)),100,.9)
        repeat(3){guard.record(key,tap)}
        assertTrue(guard.blocked(key,tap))
        assertFalse(guard.blocked(other,tap))
        now=31000L
        assertFalse(guard.blocked(key,tap))
    }
}
