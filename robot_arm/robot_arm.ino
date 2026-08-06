#include <Servo.h>

Servo s1;
Servo s2;

String input = "";

void setup() {
  Serial.begin(9600);

  s1.attach(9);
  s2.attach(10);
}

void loop() {
  if (Serial.available()) {
    input = Serial.readStringUntil('\n');

    int commaIndex = input.indexOf(',');

    if (commaIndex > 0) {
      int angle1 = input.substring(0, commaIndex).toInt();
      int angle2 = input.substring(commaIndex + 1).toInt();

      angle1 = constrain(angle1, 0, 180);
      angle2 = constrain(angle2, 0, 180);

      s1.write(angle1);
      s2.write(angle2);
    }
  }
}