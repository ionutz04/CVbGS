// Moves servo 2 slowly to an angle typed in the serial monitor, to find the level of the plate
#include <Arduino.h>
#include <Servo.h>

const uint8_t TILT_PIN = 10;

Servo tiltServo;
int angle = 90;  // start position, the level of the plate

void setup() {
  Serial.begin(9600);
  tiltServo.write(angle);
  tiltServo.attach(TILT_PIN);
  Serial.println("Type an angle from 0 to 180");
}

void loop() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (line.length() == 0 || !isDigit(line[0])) return;
  const int target = constrain(line.toInt(), 0, 180);
  while (angle != target) {
    angle += target > angle ? 1 : -1;
    tiltServo.write(angle);
    delay(20);
  }
  Serial.print("Servo 2 at ");
  Serial.println(angle);
}
