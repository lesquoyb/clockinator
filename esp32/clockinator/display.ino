#include "globals.h"
#include <GxEPD2_BW.h>
#include <Preferences.h>
#include "DisplayRefreshPolicy.h"

static DisplayRefreshPolicy refreshPolicy;
static unsigned refreshMinutes = 0;
#include <Fonts/FreeMonoBold12pt7b.h>


// The screen pins
#define EPD_CS   5
#define EPD_DC   16
#define EPD_RST  17
#define EPD_BUSY 4

// Text properties
#define SHOW_TEXT_SIZE  1


// This bool is used to check if we alternated between drawing clock to raw messages by saving false in the show function and true in the drawClock
// This can be used to force a full screen redraw only when needed.
bool was_previously_drawing = false; 

// The variable to manipulate to interact with the screen
GxEPD2_BW<GxEPD2_370_GDEY037T03, GxEPD2_370_GDEY037T03::HEIGHT> display(
  GxEPD2_370_GDEY037T03(
      EPD_CS,
      EPD_DC,
      EPD_RST,
      EPD_BUSY
  )
);

void initDisplay(){
  Preferences prefs;
  prefs.begin("display", true);
  refreshMinutes = prefs.getUInt("refreshMinutes", 0);
  prefs.end();
  if (refreshMinutes > 1440) refreshMinutes = 0;
  refreshPolicy.setMinutes(refreshMinutes);
  display.init(115200);
  display.setRotation(1); // Landscape
}


void show(const char* line1){
  show(line1, "");
}

void show(const char *line1, const char *line2) {
    display.setFullWindow();
    display.firstPage();
    display.setTextSize(SHOW_TEXT_SIZE);
    do {
        display.fillScreen(GxEPD_WHITE);
        display.setTextColor(GxEPD_BLACK);
        display.setFont(&FreeMonoBold12pt7b);

        display.setCursor(10, 50);
        display.print(line1);

        display.setCursor(10, 90);
        display.print(line2);

    } while (display.nextPage());

    was_previously_drawing = false;
}

static bool fullClockRefreshRequested = true;
time_t lastClockMinute = -1;

void requestFullClockRefresh() { fullClockRefreshRequested = true; }
void queueInitialClockRefresh() { refreshPolicy.synchronized(millis()); }
void noteClockLinkChange() { refreshPolicy.linkChanged(millis()); }
void setDisplayRefreshMinutes(unsigned minutes) {
  if (minutes > 1440 || minutes == refreshMinutes) return;
  refreshMinutes = minutes;
  refreshPolicy.setMinutes(minutes);
  Preferences prefs;
  prefs.begin("display", false);
  prefs.putUInt("refreshMinutes", minutes);
  prefs.end();
}
void serviceClockRefresh() {
  if (refreshPolicy.due(millis(), clockConnectionsReadyForRefresh())) {
    requestFullClockRefresh();
    drawClock();
  }
}

static const char* nextClockEventLabel() {
  switch (next_alarm_type) {
    case RT_LOCK_PHONE: return "Focus";
    case RT_BEDTIME: return "Bedtime";
    case RT_WAKEUP: return "Wake-up";
    default: return "Next alarm";
  }
}

static void drawConnections(int right) {
  const int top = 16;
  if (is_bluetooth_connected) {
    const int x = right - 9;
    display.drawLine(x, top, x, top + 17, GxEPD_BLACK);
    display.drawLine(x, top, x + 5, top + 4, GxEPD_BLACK);
    display.drawLine(x + 5, top + 4, x - 6, top + 14, GxEPD_BLACK);
    display.drawLine(x - 6, top + 3, x + 5, top + 13, GxEPD_BLACK);
    display.drawLine(x + 5, top + 13, x, top + 17, GxEPD_BLACK);
  }
  if (is_wifi_connected) {
    const int x = right - 36;
    const int y = top + 15;
    display.fillCircle(x, y, 15, GxEPD_BLACK);
    display.fillCircle(x, y, 12, GxEPD_WHITE);
    display.fillCircle(x, y, 8, GxEPD_BLACK);
    display.fillCircle(x, y, 5, GxEPD_WHITE);
    display.fillRect(x - 15, y - 15, 5, 30, GxEPD_WHITE);
    display.fillRect(x + 11, y - 15, 5, 30, GxEPD_WHITE);
    display.fillRect(x - 15, y - 4, 31, 20, GxEPD_WHITE);
    display.fillCircle(x, y + 1, 2, GxEPD_BLACK);
  }
}

void drawClock() {
  const time_t now = start_time + (millis() / 1000);
  const bool synchronized = start_time != 0;
  struct tm timeinfo;
  localtime_r(&now, &timeinfo);

  char clockText[6] = "--:--";
  char dateText[24] = "Time not synced";
  if (synchronized) {
    strftime(clockText, sizeof(clockText), "%H:%M", &timeinfo);
    strftime(dateText, sizeof(dateText), "%a %d %b", &timeinfo);
  }

  // Snapshot the next time and its label for the complete page draw.
  const time_t next = next_alarm;
  const bool hasNext = synchronized && next > 0;
  const char* nextLabel = nextClockEventLabel();
  char nextTime[6] = {};
  char nextDate[24] = {};
  if (hasNext) {
    struct tm alarmTime;
    localtime_r(&next, &alarmTime);
    strftime(nextTime, sizeof(nextTime), "%H:%M", &alarmTime);
    if (alarmTime.tm_year == timeinfo.tm_year && alarmTime.tm_yday == timeinfo.tm_yday) {
      strcpy(nextDate, "Today");
    } else {
      strftime(nextDate, sizeof(nextDate), "%a %d %b", &alarmTime);
    }
  }
  const int volume = getAlarmVolume();

  const bool fullRefresh = !was_previously_drawing || fullClockRefreshRequested;
  if (fullRefresh) {
    display.setFullWindow();
  } else {
    display.setPartialWindow(0, 0, display.width(), display.height());
  }

  const int margin = 16;
  const int footerTop = display.height() - 72;
  const int right = display.width() - margin;

  display.firstPage();
  do {
    display.fillScreen(GxEPD_WHITE);
    display.setTextColor(GxEPD_BLACK);
    display.setFont(NULL);
    display.setTextWrap(false);

    display.setTextSize(2);
    display.setCursor(margin, 17);
    display.print(dateText);
    drawConnections(right);

    const int clockScale = (display.width() - 2 * margin) / (5 * 6);
    display.setTextSize(clockScale);
    display.setCursor((display.width() - (5 * 6 - 1) * clockScale) / 2, 51);
    display.print(clockText);

    display.drawFastHLine(margin, footerTop, right - margin, GxEPD_BLACK);
    display.setTextSize(2);
    if (hasNext) {
      display.setCursor(margin, footerTop + 11);
      display.print(nextLabel);
      display.setTextSize(3);
      display.setCursor(margin, footerTop + 34);
      display.print(nextTime);
      display.setTextSize(2);
      display.setCursor(margin + 101, footerTop + 40);
      display.print(nextDate);
    } else {
      display.setCursor(margin, footerTop + 30);
      display.print(synchronized ? "No alarm scheduled" : "Connect to set time");
    }

    display.setTextSize(2);
    display.setCursor(right - 69, footerTop + 11);
    display.print("Vol");
    for (int level = 1; level <= 5; ++level) {
      const int height = 5 + 3 * level;
      const int x = right - 70 + (level - 1) * 14;
      const int y = footerTop + 54 - height;
      if (level <= volume) display.fillRect(x, y, 10, height, GxEPD_BLACK);
      else display.drawRect(x, y, 10, height, GxEPD_BLACK);
    }
    display.setTextWrap(true);
  } while (display.nextPage());

  was_previously_drawing = true;
  lastClockMinute = now / 60;
  fullClockRefreshRequested = false;
  if (fullRefresh) refreshPolicy.refreshed(millis(), clockConnectionsReadyForRefresh());
}
