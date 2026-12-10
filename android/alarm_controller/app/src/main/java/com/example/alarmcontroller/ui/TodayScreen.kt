package com.example.alarmcontroller.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Lightbulb
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.example.alarmcontroller.alarm.AlarmItem
import com.example.alarmcontroller.alarm.RingtoneType
import kotlinx.coroutines.delay
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

fun RingtoneType.displayLabel(): String = when (this) {
    RingtoneType.LOCK_PHONE -> "Focus"
    RingtoneType.BEDTIME -> "Bedtime"
    RingtoneType.WAKEUP -> "Wake-up"
}

@Composable
internal fun formatRoutineTime(hour: Int, minute: Int): String {
    val formatter = android.text.format.DateFormat.getTimeFormat(LocalContext.current)
    // A routine time has no date or offset. Format its wall-clock fields as-is.
    formatter.timeZone = java.util.TimeZone.getTimeZone("UTC")
    return formatter.format(Date((hour * 60L + minute) * 60_000L))
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun TodayScreen(
    alarms: List<AlarmItem>,
    connected: Boolean,
    pendingSync: Boolean,
    onCreate: () -> Unit,
    onOpenClock: () -> Unit,
    onOpenRoutines: () -> Unit,
    onEdit: (AlarmItem) -> Unit,
    onSkip: (UpcomingEvent) -> Unit,
    lightOn: Boolean? = null,
    onLightChange: (Boolean) -> Unit = {}
) {
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) {
        while (true) {
            now = System.currentTimeMillis()
            delay(30_000)
        }
    }
    val events = remember(alarms, now) { upcomingEvents(alarms, now) }
    val timeFormat = android.text.format.DateFormat.getTimeFormat(LocalContext.current)
    val locale = Locale.getDefault()
    val dateFormat = SimpleDateFormat(
        android.text.format.DateFormat.getBestDateTimePattern(locale, "EEE MMM d"),
        locale
    )
    val colors = MaterialTheme.colorScheme
    val type = MaterialTheme.typography

    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.TopCenter) {
        LazyColumn(
            modifier = Modifier.widthIn(max = 640.dp).fillMaxWidth().fillMaxHeight(),
            contentPadding = PaddingValues(start = 20.dp, end = 20.dp, top = 8.dp, bottom = 24.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            item {
                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(16.dp),
                    color = colors.surfaceContainer,
                    contentColor = colors.onSurface
                ) {
                    Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        val next = events.firstOrNull()
                        if (next == null) {
                            Text("No upcoming events", style = type.headlineSmall)
                            Text(
                                if (alarms.isEmpty()) "Choose when to start Focus, wind down and wake up."
                                else "Review dates and paused routines in Routines.",
                                style = type.bodyMedium
                            )
                            if (alarms.isEmpty()) {
                                Button(onClick = onCreate) { Text("Create routine") }
                            } else {
                                Button(onClick = onOpenRoutines) { Text("Review routines") }
                            }
                        } else {
                            val date = Date(next.timeMillis)
                            val slot = next.alarm.slot(next.type)
                            val actions = listOfNotNull(
                                "Phone".takeIf { slot.ringOnPhone },
                                "Clock".takeIf { slot.ringOnDevice },
                                when (slot.lightAction) {
                                    0 -> "Lamp off"
                                    1 -> "Lamp on"
                                    else -> null
                                }
                            )
                            Text("Next scheduled · ${next.type.displayLabel()}", style = type.titleMedium)
                            Text(
                                timeFormat.format(date),
                                style = type.displayMedium.copy(fontFeatureSettings = "tnum")
                            )
                            Text("${dateFormat.format(date)} · ${next.alarm.title}", style = type.bodyLarge)
                            if (actions.isNotEmpty()) {
                                Text(actions.joinToString(" · "), style = type.bodyMedium, color = colors.onSurfaceVariant)
                            }
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Button(onClick = { onEdit(next.alarm) }) { Text("Edit routine") }
                                if (!next.alarm.isDismissed(next.type)) {
                                    TextButton(onClick = { onSkip(next) }) { Text("Skip once") }
                                }
                            }
                        }
                    }
                }
            }
            item {
                Column {
                    ListItem(
                        headlineContent = { Text("Clock lamp") },
                        supportingContent = {
                            Text(when {
                                !connected -> "Requires a connection"
                                lightOn == null -> "Waiting for lamp status"
                                lightOn -> "On"
                                else -> "Off"
                            })
                        },
                        leadingContent = { Icon(Icons.Default.Lightbulb, contentDescription = null) },
                        trailingContent = {
                            Switch(
                                checked = lightOn == true,
                                onCheckedChange = onLightChange,
                                enabled = connected && lightOn != null,
                                modifier = Modifier.semantics { contentDescription = "Clock lamp" }
                            )
                        },
                        colors = ListItemDefaults.colors(containerColor = colors.background)
                    )
                    HorizontalDivider()
                    Surface(onClick = onOpenClock, color = colors.background) {
                        ListItem(
                            headlineContent = { Text(if (connected) "Clock controls" else "Connect clock") },
                            supportingContent = {
                                Text(when {
                                    pendingSync -> "Routine changes waiting to sync"
                                    connected -> "Connected"
                                    else -> "Offline"
                                })
                            },
                            trailingContent = {
                                Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null)
                            },
                            colors = ListItemDefaults.colors(containerColor = colors.background)
                        )
                    }
                }
            }
            if (events.size > 1) {
                item {
                    Text("Coming up", style = type.titleLarge)
                }
                items(events.drop(1).take(5), key = { "${it.alarm.id}:${it.type}" }) { event ->
                    val date = Date(event.timeMillis)
                    Surface(
                        onClick = { onEdit(event.alarm) },
                        color = colors.surfaceContainerLow,
                        shape = RoundedCornerShape(12.dp)
                    ) {
                        ListItem(
                            headlineContent = {
                                Text("${timeFormat.format(date)} · ${event.type.displayLabel()}")
                            },
                            supportingContent = {
                                Text("${dateFormat.format(date)} · ${event.alarm.title}")
                            },
                            colors = ListItemDefaults.colors(containerColor = colors.surfaceContainerLow)
                        )
                    }
                }
            }
        }
    }
}
