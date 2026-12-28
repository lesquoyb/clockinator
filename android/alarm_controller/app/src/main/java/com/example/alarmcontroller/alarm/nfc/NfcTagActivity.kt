package com.example.alarmcontroller.alarm.nfc

import android.app.Activity
import android.content.Intent
import android.nfc.NfcAdapter
import android.os.Bundle
import com.example.alarmcontroller.MainActivity

/**
 * Invisible entry point for tags scanned while the app is not in the foreground.
 *
 * Android intent filters can select text tags but not their content, so this
 * activity checks the text and opens the app only for ODODO and OBOULO. Any other
 * tag is dropped without showing anything.
 *
 * While MainActivity is in the foreground its own NFC dispatch takes priority, so
 * every tag can still be read and written there.
 */
class NfcTagActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (intent?.action == NfcAdapter.ACTION_NDEF_DISCOVERED &&
            NfcActionHandler.isRoutineTag(NfcTagReader.readText(intent))
        ) {
            startActivity(
                Intent(intent)
                    .setClass(this, MainActivity::class.java)
                    .setFlags(
                        Intent.FLAG_ACTIVITY_NEW_TASK or
                            Intent.FLAG_ACTIVITY_CLEAR_TOP or
                            Intent.FLAG_ACTIVITY_SINGLE_TOP
                    )
            )
        }
        // Theme.NoDisplay requires finishing before onResume.
        finish()
    }
}
