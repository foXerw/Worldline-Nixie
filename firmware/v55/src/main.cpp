#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include "output.hpp"
#include "web.h"

WebServer web(80);
Preferences prefs;
SerialPreview preview;
Output& output = preview;
String target = "1.048596";
uint32_t seed, started;
bool moving, storageReady;

bool validText(const String& s) {
    return s.length() == 8 && wl::worldline(s.c_str())[1] == 2;
}

uint32_t progress() {
    if (!moving) return wl::last_stop_ms;
    auto elapsed = uint32_t(millis() - started);
    if (elapsed < wl::last_stop_ms) return elapsed;
    moving = false;
    return wl::last_stop_ms;
}

void state() {
    char json[140];
    snprintf(json, sizeof(json),
        "{\"target\":\"%s\",\"seed\":%lu,\"elapsed\":%lu}",
        target.c_str(), (unsigned long)seed, (unsigned long)progress());
    web.sendHeader("Cache-Control", "no-store");
    web.send(200, "application/json", json);
}

void command() {
    // Custom header prevents cross-site form submissions. No CORS.
    String value = web.arg("target");
    if (web.header("X-Worldline") != "55" || !validText(value)) {
        web.send(400, "text/plain", "Invalid request");
        return;
    }
    if (web.arg("save") == "1") {
        if (!storageReady || (prefs.getString("target", "") != value &&
            !prefs.putString("target", value))) {
            web.send(503, "text/plain", "NVS error");
            return;
        }
    }
    target = value;
    seed = esp_random();
    started = millis();
    moving = web.arg("instant") != "1";
    state();
}

void setup() {
    Serial.begin(115200);
    storageReady = prefs.begin("worldline55", false);
    String saved = prefs.getString("target", "");
    if (validText(saved)) target = saved;
    output.begin();
    output.present(wl::worldline(target.c_str()));
    WiFi.mode(WIFI_AP);
    char password[17];
    snprintf(password, sizeof(password), "%08lx%08lx",
             (unsigned long)esp_random(), (unsigned long)esp_random());
    if (!WiFi.softAP("Worldline-55", password)) {
        Serial.println("AP failed");
        return;
    }
    Serial.printf("Worldline-55 password %s http://%s/\n", password,
                  WiFi.softAPIP().toString().c_str());
    const char* headers[] = {"X-Worldline"};
    web.collectHeaders(headers, 1);
    web.on("/", HTTP_GET, [](){ web.send_P(200, "text/html; charset=utf-8", page); });
    web.on("/state", HTTP_GET, state);
    web.on("/set", HTTP_POST, command);
    web.begin();
}

void loop() {
    web.handleClient();
    static wl::Frame previous{};
    const auto frame = wl::jump(target.c_str(), progress(), seed);
    if (frame != previous) {
        output.present(frame);
        previous = frame;
    }
    delay(2);
}
