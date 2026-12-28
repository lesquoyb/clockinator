package com.example.alarmcontroller.alarm

import com.example.alarmcontroller.alarm.nfc.NfcActionHandler
import com.example.alarmcontroller.alarm.nfc.NfcTagReader
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NfcTagTest {
    private fun textPayload(text: String, lang: String = "en") =
        byteArrayOf(lang.length.toByte()) + lang.toByteArray() + text.toByteArray()

    @Test fun routineTagsOpenTheApp() {
        for (text in listOf("ODODO", "OBOULO", "ododo", " Oboulo\n")) {
            assertTrue(text, NfcActionHandler.isRoutineTag(text))
        }
    }

    @Test fun otherTagsDoNotOpenTheApp() {
        for (text in listOf(null, "", "hello", "ODODO2", "https://example.com/ODODO")) {
            assertFalse("$text", NfcActionHandler.isRoutineTag(text))
        }
    }

    @Test fun textIsReadWhateverTheLanguageCode() {
        assertEquals("ODODO", NfcTagReader.decodeTextPayload(textPayload("ODODO")))
        assertEquals("OBOULO", NfcTagReader.decodeTextPayload(textPayload("OBOULO", "fr-FR")))
    }

    @Test fun utf16TextIsRead() {
        val payload = byteArrayOf((0x80 or 2).toByte()) + "en".toByteArray() +
            "ODODO".toByteArray(Charsets.UTF_16)
        assertEquals("ODODO", NfcTagReader.decodeTextPayload(payload))
    }

    @Test fun malformedTextIsIgnored() {
        assertNull(NfcTagReader.decodeTextPayload(byteArrayOf()))
        assertNull(NfcTagReader.decodeTextPayload(byteArrayOf(10, 1)))
    }
}
