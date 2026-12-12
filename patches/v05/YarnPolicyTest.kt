package app.gamelearner.agent

import org.junit.Assert.*
import org.junit.Test

class YarnPolicyTest {
    private val full = YarnMove(30,75,"red",10,10,false,1)
    private val partial = YarnMove(60,75,"blue",30,5,false,1)
    private val rack = YarnMove(20,65,"blue",10,10,true,1)
    private fun state(vararg m: YarnMove, free: Int = 2, belt: Int = 3) =
        YarnState("play",free,belt,listOf(15,20,85,52),m.toList())
    @Test fun favorsFullyConsumableSpool() {
        assertEquals(full,YarnPolicy.choose(state(partial,full)) { YarnEvidence() })
    }
    @Test fun reusesRackWhenUseful() {
        assertEquals(rack,YarnPolicy.choose(state(full,rack)) { YarnEvidence() })
    }
    @Test fun doesNotFillLastRackWithUnfinishedSpool() {
        assertNull(YarnPolicy.choose(state(partial,free=0)) { YarnEvidence() })
    }
    @Test fun doesNotLaunchWithNoBeltRoom() {
        assertNull(YarnPolicy.choose(state(full,belt=0)) { YarnEvidence() })
    }
    @Test fun rejectsUnknownReachAndInsufficientLinkedRoom() {
        assertNull(YarnPolicy.choose(state(full.copy(reachable=0),full.copy(linked=3),free=1,belt=2)) { YarnEvidence() })
    }
    @Test fun observedFailureChangesActualChoice() {
        assertEquals(partial,YarnPolicy.choose(state(full,partial)) {
            if(it==full) YarnEvidence(exactBad=2) else YarnEvidence()
        })
    }
    @Test fun humanRejectionOverridesLearnedSuccess() {
        assertNull(YarnPolicy.choose(state(full)) { YarnEvidence(exactGood=20,humanBad=1) })
    }
    @Test fun progressRequiresBoardEvidenceOrWin() {
        val s=state(full)
        val m=YarnMeta(s.fingerprint,full.id,full.feature(s.freeRack),"red",10,2,100,s.board)
        assertEquals(m,YarnMeta.parse(m.encode()))
        assertEquals("unknown",YarnPolicy.outcome(m,s,100,true))
        assertEquals("progress",YarnPolicy.outcome(m,s,90,true))
        assertEquals("no_change",YarnPolicy.outcome(m,s,100,false))
        assertEquals("failure",YarnPolicy.outcome(m,s.copy(phase="loss"),100,true))
        assertEquals("progress",YarnPolicy.outcome(m,s.copy(phase="win"),100,true))
    }
    @Test fun menuRequiresPhaseAndFreeLabel() {
        assertEquals("loss",FreeMenuPolicy.phase(listOf("LEVEL FAILED","Retry")))
        assertTrue(FreeMenuPolicy.accepts("loss","Retry"))
        assertTrue(FreeMenuPolicy.accepts("win","Next Level"))
        assertFalse(FreeMenuPolicy.accepts("unknown","Retry"))
        assertFalse(FreeMenuPolicy.accepts("win","Watch video"))
        assertTrue(FreeMenuPolicy.risky("500 coins"))
        assertEquals("blocked",FreeMenuPolicy.phase(listOf("Level Complete","Watch Ad")))
    }
}
