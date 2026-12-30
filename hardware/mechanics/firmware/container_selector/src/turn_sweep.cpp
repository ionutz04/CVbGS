// Turns servo 1 from 0 to 180 degrees and back in steps, to find the angles of the compartments
#include <Arduino.h>
#include <Servo.h>

const uint8_t TURN_PIN = 9;   // Servo 1: turns the plate
const uint8_t TILT_PIN = 10;  // Servo 2: tilts the plate

const int LEVEL = 90;         // servo 2 angle at which the plate is level
const int TILT = 50;          // tilt from level, held during the whole test
const int STEP = 15;          // degrees per move
const unsigned long STEP_DELAY = 1000;  // ms between moves

Servo turnServo;
Servo tiltServo;

void turnTo(int angle) {
  turnServo.write(angle);
  Serial.print("Turn: ");
  Serial.println(angle);
  delay(STEP_DELAY);
}

void setup() {
  Serial.begin(9600);
  // Set the position before attach(), so that the first pulse is already the right one
  tiltServo.write(LEVEL - TILT);
  tiltServo.attach(TILT_PIN);
  delay(1000);
  turnServo.write(0);
  turnServo.attach(TURN_PIN);
  delay(1000);
}

void loop() {
  for (int angle = 0; angle <= 180; angle += STEP) turnTo(angle);
  for (int angle = 180 - STEP; angle > 0; angle -= STEP) turnTo(angle);
}
