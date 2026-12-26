// ros2_robotics_course: diff_drive_driver_py/firmware/motor_board_pid/motor_board_pid.ino
// The board keeps the wheel speed itself: motor_board.ino plus a PID controller (Arduino Uno).
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
//   computer -> board   "M 10.00\n"      wheel speed in rad/s
//   board -> computer   "E 5230 132\n"   board time in ms, encoder ticks
//
// duty = first guess + KP * error + KI * integral     (KD = 0: the measured speed is noisy)
//
// If the wheel runs at full speed and never slows down, the encoder counts in the wrong
// direction: exchange the wires A and B.
//
// The motor driver has one PWM input (speed) and one direction input.
// Test it without ROS: Serial Monitor, 115200 baud, line ending "New Line".

const int PWM_PIN = 5;                  // to the motor driver: speed
const int DIR_PIN = 4;                  // to the motor driver: direction
const int A_PIN = 2;                    // encoder, signal A
const int B_PIN = 3;                    // encoder, signal B
const float MAX_SPEED = 20.0;           // rad/s of the wheel at 100 % and a full battery
const float RAD_PER_TICK = 2 * PI / 1320;   // 1320 ticks for one wheel turn
const float DT = 0.02;                  // s between two corrections
const float KP = 0.05;
const float KI = 0.3;
const unsigned long TIME_LIMIT = 500;   // ms: an older command is not used
const unsigned long CONTROL_TIME = 20;  // ms, the same as DT
const unsigned long ANSWER_TIME = 50;   // ms between two answers

String line = "";
unsigned long lastCommand = 0;
unsigned long lastAnswer = 0;
unsigned long lastControl = 0;
float target = 0;                       // rad/s, the last command
float integral = 0;                     // the sum of the errors
long lastTicks = 0;
volatile long ticks = 0;                // changed inside an interrupt

void setDuty(float duty) {
  duty = constrain(duty, -1.0, 1.0);
  digitalWrite(DIR_PIN, duty < 0 ? HIGH : LOW);
  analogWrite(PWM_PIN, abs(duty) * 255);
}

long readTicks() {
  noInterrupts();                       // no change while we copy the number
  long n = ticks;
  interrupts();
  return n;
}

void control() {
  long n = readTicks();
  float speed = (n - lastTicks) * RAD_PER_TICK / DT;
  lastTicks = n;
  float error = target - speed;
  float duty = target / MAX_SPEED + KP * error + KI * integral;
  if (abs(duty) < 1.0) {                // at the limit, the sum must not grow
    integral += error * DT;
  }
  if (target == 0) {                    // stop: no power, and forget the past
    integral = 0;
    duty = 0;
  }
  setDuty(duty);
}

void obey(String command) {
  if (command.startsWith("M ")) {
    target = command.substring(2).toFloat();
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
  Serial.print("E ");
  Serial.print(millis());
  Serial.print(" ");
  Serial.println(readTicks());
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
    target = 0;
  }
  if (millis() - lastControl >= CONTROL_TIME) {
    lastControl += CONTROL_TIME;
    control();
  }
  if (millis() - lastAnswer >= ANSWER_TIME) {
    lastAnswer = millis();
    sendTicks();
  }
}
