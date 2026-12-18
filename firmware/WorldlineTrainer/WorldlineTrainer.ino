// USB-powered ESP32-DevKitC V4 only. No connection to the IN-14 hardware.
#include <Arduino.h>
#include "trainer.hpp"
#include "oled.hpp"

constexpr int buttonPin = 27;
constexpr int bootPin = 0;
constexpr int dataPin = 23;
constexpr int shiftClock = 18;
constexpr int latchPin = 19;
constexpr int disablePin = 25;  // 10 kOhm external pull-up to 3V3
trainer::Device device;
trainer::Button button;
bool hasScreen = false;
wl::Frame previous{};

void writeDisplay(const wl::Frame& frame) {
    // First byte goes to the far left after 8 bytes. A lone chip keeps V8.
    digitalWrite(latchPin, LOW);
    for (const auto pin : frame)
        shiftOut(dataPin, shiftClock, MSBFIRST, trainer::segments(pin));
    digitalWrite(latchPin, HIGH);
    // Leave OE pulled high until a whole, known frame has been latched.
    static bool enabled = false;
    if (!enabled) {
        pinMode(disablePin, OUTPUT);
        digitalWrite(disablePin, LOW);
        enabled = true;
    }

    if (hasScreen && !oled::show(frame)) {
        hasScreen = false;
        Serial.println("I2C error. Unplug USB before checking wires.");
    }
    for (auto pin : frame)
        Serial.print(pin == 2 ? '.' : pin == 0 ? ' ' : char('0' + (pin - 2) % 10));
    Serial.println();
}

void setup() {
    Serial.begin(115200);
    pinMode(disablePin, INPUT_PULLUP);
    for (auto pin : {shiftClock, dataPin, latchPin}) {
        pinMode(pin, OUTPUT);
        digitalWrite(pin, LOW);
    }
    pinMode(bootPin, INPUT_PULLUP);
    pinMode(buttonPin, INPUT_PULLUP);
    delay(120);
    hasScreen = oled::begin();
    Serial.println(hasScreen ? "OLED found" : "No OLED. Serial and LED mode.");
    Serial.println("j = jump, t = test. Wait for READY.");
    device.begin(millis());
}

void loop() {
    const std::uint32_t now = millis();
    const bool pressed = digitalRead(bootPin) == LOW || digitalRead(buttonPin) == LOW;
    if (button.update(pressed, now)) device.request('j', now);
    if (Serial.available()) device.request(char(Serial.read()), now);

    const bool wasBusy = device.busy();
    const auto frame = device.frame(now);
    if (frame != previous) {
        writeDisplay(frame);
        previous = frame;
    }
    if (wasBusy && !device.busy()) Serial.println("READY");
    delay(5);
}
