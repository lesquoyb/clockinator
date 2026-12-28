package com.example.alarmcontroller.alarm.nfc

import android.content.Intent
import android.nfc.NdefMessage
import android.nfc.NdefRecord
import android.nfc.NfcAdapter
import android.os.Build

/** Reads the text stored on a scanned NFC tag. */
object NfcTagReader {

    /** Returns the first NDEF TEXT record carried by [intent], or null if there is none. */
    fun readText(intent: Intent): String? {
        val rawMessages = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            intent.getParcelableArrayExtra(NfcAdapter.EXTRA_NDEF_MESSAGES, NdefMessage::class.java)
        } else {
            @Suppress("DEPRECATION")
            intent.getParcelableArrayExtra(NfcAdapter.EXTRA_NDEF_MESSAGES)
        } ?: return null

        for (raw in rawMessages) {
            val msg = raw as? NdefMessage ?: continue
            for (record in msg.records) {
                if (record.tnf != NdefRecord.TNF_WELL_KNOWN) continue
                if (!record.type.contentEquals(NdefRecord.RTD_TEXT)) continue
                decodeTextPayload(record.payload)?.let { return it }
            }
        }
        return null
    }

    /**
     * Decodes an NDEF TEXT record payload, or returns null if it is malformed:
     *   Byte 0    : status byte  (bits 0-5 = lang length, bit 7 = UTF-16 flag)
     *   Bytes 1..N: language code (e.g. "en")
     *   Rest      : actual text (UTF-8 or UTF-16)
     */
    internal fun decodeTextPayload(payload: ByteArray): String? = try {
        val statusByte = payload[0].toInt() and 0xFF
        val isUtf16    = (statusByte and 0x80) != 0
        val langLen    = statusByte and 0x3F
        val encoding   = if (isUtf16) Charsets.UTF_16 else Charsets.UTF_8
        String(payload, 1 + langLen, payload.size - 1 - langLen, encoding).trim()
    } catch (_: Exception) { null }
}
