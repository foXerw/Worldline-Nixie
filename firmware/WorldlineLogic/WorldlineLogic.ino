// WL-04-L only. LED logic fixture, never connect to a tube driver.
#include <Arduino.h>
#include "channels.hpp"

constexpr int dataOut=23, shiftClk=18, latchClk=19, blankPin=25, echoPin=32;
constexpr fixture::Word challenge{0x53,0xc1,0x87,0x3c,0x46,0x69,0xb4,0x1d,0xe2};
constexpr fixture::Word zero{};
unsigned scanChannel=0;
uint32_t changed=0;
bool active=false;

// Sample QH' before the rising edge advances the shift register.
fixture::Word transfer72(const fixture::Word& word) {
    fixture::Word previous{};
    for (int i=8; i>=0; --i) {
        for (int bit=7; bit>=0; --bit) {
            digitalWrite(dataOut, (word[i]>>bit)&1);
            delayMicroseconds(3);
            previous[i] |= digitalRead(echoPin)<<bit;
            digitalWrite(shiftClk,HIGH);
            delayMicroseconds(3);
            digitalWrite(shiftClk,LOW);
        }
    }
    return previous;
}
void commitLEDs() {
    digitalWrite(latchClk,HIGH);
    delayMicroseconds(3);
    digitalWrite(latchClk,LOW);
}
void stopLEDs() {
    digitalWrite(blankPin,HIGH);
    transfer72(zero);
    commitLEDs();
    scanChannel=0;
    active=false;
}
void showLEDs(const fixture::Word& next, bool checkOnly) {
    digitalWrite(blankPin,HIGH);
    transfer72(challenge);
    const bool markerOK=transfer72(next)==challenge;
    const bool frameOK=transfer72(next)==next;
    if (!markerOK || !frameOK) {
        stopLEDs();
        Serial.println("ECHO FAIL - outputs disabled");
        return;
    }
    commitLEDs();
    if (checkOnly) {
        stopLEDs();
        Serial.println("ECHO OK - OFF");
        return;
    }
    digitalWrite(blankPin,LOW);
    active=true;
    changed=millis();
}
void nextLED() {
    ++scanChannel;
    if (scanChannel>71) {
        stopLEDs();
        Serial.println("END - OFF");
        return;
    }
    showLEDs(fixture::single(scanChannel),false);
    if (active) Serial.printf("D%u\n",scanChannel);
}
void setup() {
    pinMode(blankPin,INPUT_PULLUP);
    for (int p : {dataOut,shiftClk,latchClk}) {
        pinMode(p,OUTPUT);
        digitalWrite(p,LOW);
    }
    pinMode(echoPin,INPUT_PULLDOWN);
    transfer72(zero);
    commitLEDs();
    digitalWrite(blankPin,HIGH);
    pinMode(blankPin,OUTPUT);
    digitalWrite(blankPin,HIGH);
    Serial.begin(115200);
    Serial.println("WL-04-L OFF | c check | t scan | w 1.048596 | p point | x stop");
}
void loop() {
    if (Serial.available()) {
        int c=Serial.read();
        if (c!='\r' && c!='\n') {
            stopLEDs();
            if (c=='t') nextLED();
            else if (c=='c') showLEDs(zero,true);
            else if (c=='w') showLEDs(fixture::reading("1.048596"),false);
            else if (c=='p') showLEDs(fixture::single(11),false);
            else Serial.println("OFF");
        }
    }
    if (active && millis()-changed >= (scanChannel ? 400u : 10000u)) {
        if (scanChannel) nextLED();
        else stopLEDs();
    }
}
