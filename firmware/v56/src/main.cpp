#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include "output.hpp"
#include "web.h"
#include "input.hpp"

WebServer web(80);
Preferences prefs;
SerialPreview preview;
Output& output = preview;
String target = "1.048596";
uint32_t seed, started;
bool moving, storageReady, online;
String accessKey;
Contact jumpKey, muteKey, dialKey;
Dial dial;
int brightness=95;
bool ticking=false;
void trigger(String value,bool immediate){
    target=value;
    seed=esp_random();
    started=millis();
    moving=!immediate;
    ticking=moving;
}
bool validText(const String&);
void panel(){
    const auto now=millis();
    muteKey.press(!digitalRead(D2),now);
    if(jumpKey.press(!digitalRead(D1),now)){
        char value[12];
        unsigned long n=esp_random()%10000000;
        snprintf(value,sizeof(value),"%lu.%06lu",n/1000000,n%1000000);
        trigger(value,false);
    }
    if(dialKey.press(!digitalRead(D5),now)){
        String saved=prefs.getString("target","");
        trigger(validText(saved)?saved:String("1.048596"),false);
    }
    int delta=dial.step(digitalRead(D3)*2+digitalRead(D4));
    brightness=constrain(brightness+5*delta,25,100);
    static int previous=0;
    uint32_t age=now-started;
    if(age>=1730)ticking=false;
    int hz=ticking && !muteKey.down && digitalRead(D2)?clickHz(age):0;
    if(hz!=previous){
        if(hz) ledcWriteTone(0,hz);
        else ledcWrite(0,0);
        previous=hz;
    }
}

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
        "{\"target\":\"%s\",\"seed\":%lu,\"elapsed\":%lu,\"light\":%d,\"mute\":%d}",
        target.c_str(), (unsigned long)seed, (unsigned long)progress(),brightness,int(muteKey.down));
    web.sendHeader("Cache-Control", "no-store");
    web.send(200, "application/json", json);
}

void command() {
    // Custom header prevents cross-site form submissions. No CORS.
    String value = web.arg("target");
    if (web.header("X-Worldline") != "56" || !validText(value)) {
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
    trigger(value,web.arg("instant")=="1");
    state();
}

void setup() {
    Serial.begin(115200);
    for(int pin:{D1,D2,D3,D4,D5}) pinMode(pin,INPUT_PULLUP);
    ledcSetup(0,2400,10);
    ledcAttachPin(D10,0);
    ledcWrite(0,0);
    storageReady = prefs.begin("worldline56", false);
    String saved = prefs.getString("target", "");
    if (validText(saved)) target = saved;
    output.begin();
    output.present(wl::worldline(target.c_str()));
    WiFi.mode(WIFI_AP);
    char password[17];
    snprintf(password, sizeof(password), "%08lx%08lx",
             (unsigned long)esp_random(), (unsigned long)esp_random());
    accessKey=prefs.getString("apkey","");
    if(accessKey.length()!=16){
        accessKey=password;
        if(!storageReady || !prefs.putString("apkey",accessKey))
            Serial.println("AP key not persistent");
    }
    if (!WiFi.softAP("Worldline-56", accessKey.c_str())) {
        Serial.println("AP failed");
        return;
    }
    Serial.printf("Worldline-56 password %s http://%s/\n", accessKey.c_str(),
                  WiFi.softAPIP().toString().c_str());
    const char* headers[] = {"X-Worldline"};
    web.collectHeaders(headers, 1);
    web.on("/", HTTP_GET, [](){ web.send_P(200, "text/html; charset=utf-8", page); });
    web.on("/state", HTTP_GET, state);
    web.on("/set", HTTP_POST, command);
    web.begin();
    online=true;
}

void loop() {
    panel();
    if(online)web.handleClient();
    if(Serial.available() && Serial.read()=='?')Serial.println(accessKey);
    static wl::Frame previous{};
    const auto frame = wl::jump(target.c_str(), progress(), seed);
    if (frame != previous) {
        output.present(frame);
        previous = frame;
    }
    delay(2);
}
