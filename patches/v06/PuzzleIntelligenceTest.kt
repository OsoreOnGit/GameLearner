package app.gamelearner.agent

import org.junit.Assert.*
import org.junit.Test

class PuzzleIntelligenceTest {
    @Test fun aBuriedColorCannotBeReached() {
        val g=EdgeGrid(3,3,listOf("red","red","red","red","blue","red","red","red","red"))
        assertEquals(8,g.exposed("red"))
        assertEquals(0,g.exposed("blue"))
    }
    @Test fun anExteriorCorridorExposesTheConnectedIsland() {
        val g=EdgeGrid(4,3,listOf("red","empty","red","red","red","blue","blue","red","red","red","red","red"))
        assertEquals(2,g.exposed("blue"))
    }
    @Test fun unknownCellsAreNotPassable() {
        val g=EdgeGrid(3,3,listOf("unknown","unknown","unknown","unknown","green","unknown","unknown","unknown","unknown"))
        assertEquals(0,g.exposed("green"))
    }
    @Test fun colorClassesDistinguishBasicSpools() {
        assertEquals("blue",PuzzleColors.classify(0xff1045ff.toInt()))
        assertEquals("red",PuzzleColors.classify(0xffff1808.toInt()))
        assertEquals("green",PuzzleColors.classify(0xff00c719.toInt()))
        assertEquals("orange",PuzzleColors.classify(0xffff8800.toInt()))
        assertEquals("pink",PuzzleColors.classify(0xffff77bb.toInt()))
    }
    @Test fun recoveryIsCappedAndCarefulPaceIsSlower() {
        assertTrue(RecoveryPace.delay(10,1000)>RecoveryPace.delay(1,1000))
        assertTrue(RecoveryPace.delay(1000,1000)<=12000)
        assertTrue(RecoveryPace.afterMove(2,"yarn",false)>RecoveryPace.afterMove(1,"yarn",false))
    }
    @Test fun boardIdentityChangesAcrossDifferentPictures() {
        val a=YarnState("play",2,5,listOf(10,10,90,60),emptyList(),"a")
        assertNotEquals(a.fingerprint,a.copy(boardKey="b").fingerprint)
    }
    @Test fun freeRetryCanCoexistWithAnAdvertisementOffer() {
        assertEquals("loss",FreeMenuPolicy.phase(listOf("Level failed","Retry","Watch ad")))
        assertEquals("win",FreeMenuPolicy.phase(listOf("Level complete","Next level","Watch video")))
        assertEquals("blocked",FreeMenuPolicy.phase(listOf("Subscribe","Level complete")))
        assertFalse(FreeMenuPolicy.accepts("loss","Watch ad"))
        assertTrue(FreeMenuPolicy.accepts("loss","Try again"))
        assertTrue(FreeMenuPolicy.risky("Continue 500 coins"))
    }
}
