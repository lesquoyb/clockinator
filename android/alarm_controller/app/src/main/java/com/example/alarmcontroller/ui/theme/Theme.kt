package com.example.alarmcontroller.ui.theme

import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext

private val DarkColorScheme = darkColorScheme(
    primary = Color(0xFFF5B495),
    onPrimary = Color(0xFF3D1D10),
    primaryContainer = Color(0xFF60341F),
    onPrimaryContainer = Color(0xFFFFDCC9),
    secondary = Color(0xFFCEC3BB),
    onSecondary = Color(0xFF332C27),
    secondaryContainer = Color(0xFF403832),
    onSecondaryContainer = Color(0xFFF1E7DF),
    tertiary = Color(0xFFBFC8D6),
    onTertiary = Color(0xFF282F3C),
    tertiaryContainer = Color(0xFF3E4757),
    onTertiaryContainer = Color(0xFFDEE5F0),
    background = Color(0xFF1C1B1A),
    onBackground = Color(0xFFF1EEEA),
    surface = Color(0xFF1C1B1A),
    onSurface = Color(0xFFF1EEEA),
    surfaceVariant = Color(0xFF373431),
    onSurfaceVariant = Color(0xFFCFC7C0),
    surfaceContainer = Color(0xFF292725),
    surfaceContainerLow = Color(0xFF242220),
    surfaceContainerLowest = Color(0xFF151413),
    surfaceContainerHigh = Color(0xFF32302E),
    surfaceContainerHighest = Color(0xFF3C3936),
    surfaceTint = Color(0xFFF5B495),
    inverseSurface = Color(0xFFF1EEEA),
    inverseOnSurface = Color(0xFF302C28),
    inversePrimary = BrandPrimary,
    outlineVariant = Color(0xFF48433F),
    outline = Color(0xFFA59D96),
    error = Color(0xFFFFB4AB),
    onError = Color(0xFF690005),
    errorContainer = Color(0xFF93000A),
    onErrorContainer = Color(0xFFFFDAD6)
)

private val LightColorScheme = lightColorScheme(
    primary = BrandPrimary,
    onPrimary = Color.White,
    primaryContainer = BrandPrimaryContainer,
    onPrimaryContainer = Color(0xFF472512),
    secondary = BrandSecondary,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFECE6E0),
    onSecondaryContainer = Color(0xFF332C27),
    tertiary = BrandTertiary,
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFDFE7F1),
    onTertiaryContainer = Color(0xFF252D3A),
    background = Color(0xFFF7F6F4),
    onBackground = Color(0xFF242220),
    surface = Color(0xFFF7F6F4),
    onSurface = Color(0xFF242220),
    surfaceVariant = Color(0xFFEAE5E0),
    onSurfaceVariant = Color(0xFF57514C),
    surfaceContainer = Color(0xFFFFFFFF),
    surfaceContainerLow = Color(0xFFF0EEEB),
    surfaceContainerLowest = Color(0xFFFFFFFF),
    surfaceContainerHigh = Color(0xFFEBE7E3),
    surfaceContainerHighest = Color(0xFFE4DFDA),
    surfaceTint = BrandPrimary,
    inverseSurface = Color(0xFF302C28),
    inverseOnSurface = Color(0xFFF6F0EB),
    inversePrimary = Color(0xFFF5B495),
    outlineVariant = Color(0xFFD7D0CA),
    outline = Color(0xFF786F68),
    error = Color(0xFFBA1A1A),
    onError = Color.White,
    errorContainer = Color(0xFFFFDAD6),
    onErrorContainer = Color(0xFF410002)
)

@Composable
fun AlarmControllerTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = false,
    content: @Composable () -> Unit
) {
    val appearance = rememberAppearance()
    val effectiveDarkTheme = when (appearance.mode) {
        "light" -> false
        "dark" -> true
        else -> darkTheme
    }
    val colorScheme = when {
        (dynamicColor || appearance.dynamicColor) && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (effectiveDarkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        effectiveDarkTheme -> DarkColorScheme
        else -> LightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}
