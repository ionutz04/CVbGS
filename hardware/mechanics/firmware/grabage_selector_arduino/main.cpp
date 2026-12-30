#include <Arduino.h>
#include <Servo.h>

const uint8_t TURN_PIN = 9;  // Servo 1: turns the plate over a pair of compartments
const uint8_t TILT_PIN = 10; // Servo 2: tilts the plate to one side

// Angles in degrees, always between 0 and 180
const int TURN_A = 15;  // plate over compartments 1 and 2
const int TURN_B = 105; // plate over compartments 3 and 4
const int LEVEL = 150;  // plate level; set to 90 after moving the horn of servo 2
const int TILT_LEFT = 170;    // tilt to each side
const int TILT_RIGHT = 10; 

// Times in milliseconds
const unsigned long TURN_TIME = 600;
const unsigned long TILT_TIME = 550;
const unsigned long SETTLE_TIME = 100;
const unsigned long DROP_TIME = 1500;  // the object slides off and falls
const unsigned long PAUSE_TIME = 2000; // between two compartments

struct Compartment
{
    int turn;
    int tilt;
};

const Compartment COMPARTMENTS[] = {
  {TURN_A, TILT_LEFT},   // 1
  {TURN_A, TILT_RIGHT},  // 2
  {TURN_B, TILT_LEFT},   // 3
  {TURN_B, TILT_RIGHT},  // 4
};

Servo turnServo;
Servo tiltServo;
int turnAngle = TURN_A;
int tiltAngle = LEVEL;

int toMicros(float angle)
{
    angle = constrain(angle, 0, 180);
    return 544 + (int)(angle * (2400 - 544) / 180.0 + 0.5); // same range as Servo.write()
}

// Moves smoothly: a third of the time speeding up, a third at full speed, a third braking.
void moveTo(Servo &servo, int &current, int target, unsigned long duration)
{
    if (current == target)
        return;
    const unsigned long start = millis();
    unsigned long elapsed;
    while ((elapsed = millis() - start) < duration)
    {
        const float t = (float)elapsed / duration;
        float part;
        if (t < 1.0 / 3)
            part = 2.25 * t * t;
        else if (t < 2.0 / 3)
            part = 1.5 * t - 0.25;
        else
            part = 1 - 2.25 * (1 - t) * (1 - t);
        servo.writeMicroseconds(toMicros(current + (target - current) * part));
        delay(10);
    }
    servo.writeMicroseconds(toMicros(target));
    current = target;
}

void sendToContainer(const Compartment &c)
{

    moveTo(tiltServo, tiltAngle, LEVEL, TILT_TIME); // never turn while tilted
    moveTo(turnServo, turnAngle, c.turn, TURN_TIME);
    delay(SETTLE_TIME);
    moveTo(tiltServo, tiltAngle, c.tilt, TILT_TIME);
    delay(DROP_TIME);
    moveTo(tiltServo, tiltAngle, LEVEL, TILT_TIME);
}

void setup()
{
    Serial.begin(9600);
    // Set the position before attach(), so that the first pulse is already the right one
    tiltServo.writeMicroseconds(toMicros(LEVEL));
    tiltServo.attach(TILT_PIN);
    delay(1000);
    turnServo.writeMicroseconds(toMicros(TURN_A));
    turnServo.attach(TURN_PIN);
    delay(1000);
}

void loop()
{
    for (uint8_t i = 0; i < 4; i++)
    {
        Serial.print("Compartment ");
        Serial.println(i + 1);
        sendToContainer(COMPARTMENTS[i]);
        delay(PAUSE_TIME);
    }
}