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

void printFrame(const wl::Frame& frame) {
    for (auto pin : frame)
        Serial.print(pin == 2 ? '.' : pin == 0 ? ' ' : char('0' + (pin - 2) % 10));
    Serial.println();
}

void printStatus() {
    if (!hasScreen) Serial.println("No OLED. Serial and LED mode.");
    else Serial.println(oled::address == 0x3c ? "OLED found: 0x3C" : "OLED found: 0x3D");
    if (!device.busy()) {
        printFrame(previous);
        Serial.println("READY");
    }
}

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
    printFrame(frame);
}

// One-letter commands work immediately. Keep a bounded, whole line for
// a custom target. A ninth byte invalidates the line, never truncate it.
void readCommand(std::uint32_t now) {
    static char line[8];
    static unsigned length = 0;
    static std::uint32_t lastByte = 0;
    if (device.busy()) {
        length = 0;
        while (Serial.available() > 0) Serial.read();
        return;
    }

    if (Serial.available() > 0) {
        const char c = char(Serial.read());
        if (!length && (c == 'j' || c == 't')) {
            device.request(c, now);
            return;
        }
        if (!length && c == 's') {
            printStatus();
            return;
        }
        if (c != '\n' && c != '\r') {
            if (length < sizeof(line)) line[length] = c;
            if (length <= sizeof(line)) ++length;
            lastByte = now;
            return;
        }
    } else if (now - lastByte < 600) {
        return;
    }
    if (!length) return;
    if (length != sizeof(line) || !device.setTarget({line, sizeof(line)}, now)) {
        Serial.println("INVALID: use one digit, a dot and six digits, e.g. 0.012345");
        printStatus();
    }
    length = 0;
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
    printStatus();
    Serial.println("j = jump, t = test, s = status, or send 0.012345. Wait for READY.");
    device.begin(millis());
}

void loop() {
    const std::uint32_t now = millis();
    const bool pressed = digitalRead(bootPin) == LOW || digitalRead(buttonPin) == LOW;
    if (button.update(pressed, now)) device.request('j', now);
    readCommand(now);

    const bool wasBusy = device.busy();
    const auto frame = device.frame(now);
    if (frame != previous) {
        writeDisplay(frame);
        previous = frame;
    }
    if (wasBusy && !device.busy()) Serial.println("READY");
    delay(5);
}
