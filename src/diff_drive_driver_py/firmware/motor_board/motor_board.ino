// ros2_robotics_course: diff_drive_driver_py/firmware/motor_board/motor_board.ino
// The program on the microcontroller, for one motor (Arduino Uno).
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
//   computer -> board   "M 10.00\n"      wheel speed in rad/s
//   board -> computer   "E 5230 132\n"   board time in ms, encoder ticks
//
// The motor driver has one PWM input (speed) and one direction input.
// Test it without ROS: Serial Monitor, 115200 baud, line ending "New Line".

const int PWM_PIN = 5;                  // to the motor driver: speed
const int DIR_PIN = 4;                  // to the motor driver: direction
const int A_PIN = 2;                    // encoder, signal A
const int B_PIN = 3;                    // encoder, signal B
const float MAX_SPEED = 20.0;           // rad/s of the wheel at 100 %
const unsigned long TIME_LIMIT = 500;   // ms: an older command is not used
const unsigned long ANSWER_TIME = 50;   // ms between two answers

String line = "";
unsigned long lastCommand = 0;
unsigned long lastAnswer = 0;
volatile long ticks = 0;                // changed inside an interrupt

void setMotor(float speed) {
  float duty = constrain(abs(speed) / MAX_SPEED, 0.0, 1.0);
  digitalWrite(DIR_PIN, speed < 0 ? HIGH : LOW);
  analogWrite(PWM_PIN, duty * 255);
}

void obey(String command) {
  if (command.startsWith("M ")) {
    setMotor(command.substring(2).toFloat());
    lastCommand = millis();
  }
}

// The two signals change one after the other. Their order gives the direction.
void onA() {
  if (digitalRead(A_PIN) != digitalRead(B_PIN)) ticks++;
  else ticks--;
}

void onB() {
  if (digitalRead(A_PIN) == digitalRead(B_PIN)) ticks++;
  else ticks--;
}

void sendTicks() {
  noInterrupts();                       // no change while we copy the number
  long n = ticks;
  interrupts();
  Serial.print("E ");
  Serial.print(millis());
  Serial.print(" ");
  Serial.println(n);
}

void setup() {
  pinMode(PWM_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(A_PIN, INPUT_PULLUP);
  pinMode(B_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(A_PIN), onA, CHANGE);
  attachInterrupt(digitalPinToInterrupt(B_PIN), onB, CHANGE);
  Serial.begin(115200);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      obey(line);
      line = "";
    } else if (line.length() < 30) {
      line += c;
    }
  }
  if (millis() - lastCommand > TIME_LIMIT) {
    setMotor(0);
  }
  if (millis() - lastAnswer >= ANSWER_TIME) {
    lastAnswer = millis();
    sendTicks();
  }
}
