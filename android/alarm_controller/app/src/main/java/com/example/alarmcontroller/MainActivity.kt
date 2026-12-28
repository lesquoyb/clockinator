package com.example.alarmcontroller

import android.Manifest
import android.app.PendingIntent
import android.bluetooth.BluetoothAdapter
import android.content.Intent
import android.content.pm.PackageManager
import android.nfc.NfcAdapter
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import com.example.alarmcontroller.alarm.nfc.NfcTagReader
import com.example.alarmcontroller.communication.ble.BleAutoConnectService
import com.example.alarmcontroller.communication.ble.ClockPresenceReceiver
import com.example.alarmcontroller.ui.MainScreen
import com.example.alarmcontroller.ui.MainViewModel
import com.example.alarmcontroller.ui.theme.AlarmControllerTheme

class MainActivity : ComponentActivity() {

    private val viewModel: MainViewModel by lazy { (application as ClockApplication).clockModel() }
    private var nfcAdapter: NfcAdapter? = null

    // Tracks whether the app is currently in write-tag mode (set from NfcTagConfigScreen)
    var nfcWriteMode: String? = null  // "ODODO" | "OBOULO" | null

    fun beginNfcTagWrite(payload: String) {
        if (nfcAdapter == null) {
            Toast.makeText(this, "NFC is not available on this device.", Toast.LENGTH_SHORT).show()
            return
        }
        if (nfcAdapter?.isEnabled != true) {
            Toast.makeText(this, "Enable NFC, then tap Write again.", Toast.LENGTH_SHORT).show()
            return
        }
        nfcWriteMode = payload
        Toast.makeText(this, "Ready to write $payload. Present an NFC tag.", Toast.LENGTH_LONG).show()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        nfcAdapter = NfcAdapter.getDefaultAdapter(this)
        // A tag acts once: ignore its intent when Android recreates the activity
        // or reopens the app from the recents screen.
        val fromHistory = intent.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY != 0
        if (savedInstanceState == null && !fromHistory) checkNfcIntent(intent)

        // Retire the old waiting notification, including an already running service.
        BleAutoConnectService.stop(this)

        setContent {
            AlarmControllerTheme {
                var hasPermissions by remember { mutableStateOf(checkRequiredPermissions()) }

                val permissionLauncher = rememberLauncherForActivityResult(
                    ActivityResultContracts.RequestMultiplePermissions()
                ) { map -> hasPermissions = map.values.all { it } }

                LaunchedEffect(hasPermissions) {
                    if (hasPermissions) {
                        ClockPresenceReceiver.watch(this@MainActivity)
                        com.example.alarmcontroller.communication.ble.ClockStatusService.apply(this@MainActivity)
                    }
                    if (hasPermissions && !viewModel.isBluetoothEnabled) {
                        try {
                            startActivity(Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE))
                        } catch (_: SecurityException) {}
                    }
                }

                MainScreen(
                    viewModel = viewModel,
                    hasPermissions = hasPermissions,
                    onRequestPermissions = { permissionLauncher.launch(getRequiredPermissions()) }
                )
            }
        }
    }

    override fun onResume() {
        super.onResume()
        ClockPresenceReceiver.visible = true
        ClockPresenceReceiver.dismiss(this)
        // Enable foreground NFC dispatch so any tag can be read or written while the app is open
        val pi = PendingIntent.getActivity(
            this, 0,
            Intent(this, javaClass).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_MUTABLE
        )
        nfcAdapter?.enableForegroundDispatch(this, pi, null, null)
    }

    override fun onPause() {
        super.onPause()
        ClockPresenceReceiver.visible = false
        nfcAdapter?.disableForegroundDispatch(this)
    }

    override fun onStop() {
        super.onStop()
        // Leaving the app cancels a pending write, so the next ODODO/OBOULO scan is read, not
        // overwritten. Not in onPause: Android pauses the activity to deliver a scanned tag.
        nfcWriteMode = null
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        checkNfcIntent(intent)
    }

    /**
     * Routes NFC intents depending on the current mode:
     *  - Write mode: write the configured payload onto the scanned tag.
     *  - Normal mode: read the tag payload and dispatch to the ViewModel.
     */
    private fun checkNfcIntent(intent: Intent?) {
        val action = intent?.action ?: return
        val isNfcAction = action == NfcAdapter.ACTION_TAG_DISCOVERED ||
                          action == NfcAdapter.ACTION_NDEF_DISCOVERED ||
                          action == NfcAdapter.ACTION_TECH_DISCOVERED
        if (!isNfcAction) return

        val writePayload = nfcWriteMode
        if (writePayload != null) {
            // Write mode: encode the payload onto the tag, then exit write mode
            val tag = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                intent.getParcelableExtra(NfcAdapter.EXTRA_TAG, android.nfc.Tag::class.java)
            } else {
                @Suppress("DEPRECATION")
                intent.getParcelableExtra(NfcAdapter.EXTRA_TAG)
            }
            if (tag == null) {
                Toast.makeText(this, "Could not read the NFC tag. Try again.", Toast.LENGTH_SHORT).show()
                return
            }
            nfcWriteMode = null
            viewModel.writeNfcTag(tag, writePayload)
        } else {
            // Normal mode: read and dispatch
            val tagPayload = NfcTagReader.readText(intent)
            viewModel.onNfcTagDetected(tagPayload)
        }
    }

    // ------------------------------------------------------------------
    // Permissions
    // ------------------------------------------------------------------

    private fun getRequiredPermissions(): Array<String> {
        val perms = mutableListOf<String>()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            perms += Manifest.permission.BLUETOOTH_SCAN
            perms += Manifest.permission.BLUETOOTH_CONNECT
        } else {
            perms += Manifest.permission.BLUETOOTH
            perms += Manifest.permission.BLUETOOTH_ADMIN
            perms += Manifest.permission.ACCESS_FINE_LOCATION
            perms += Manifest.permission.ACCESS_COARSE_LOCATION
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            perms += Manifest.permission.POST_NOTIFICATIONS
        }
        return perms.toTypedArray()
    }

    private fun checkRequiredPermissions() =
        getRequiredPermissions().all {
            ContextCompat.checkSelfPermission(this, it) == PackageManager.PERMISSION_GRANTED
        }
}
