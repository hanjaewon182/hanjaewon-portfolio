// 실습 2. 시리얼 통신으로 LED 신호등 제어
// 1 → 초록, 2 → 노랑, 3 → 빨강 LED ON / 0 → 전부 OFF
// 그 외 입력 → "Invalid data!" 출력

const int GREEN_LED  = 11;
const int YELLOW_LED = 12;
const int RED_LED    = 13;

void allOff() {
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  allOff();
  Serial.println("Enter 0~3 (1:Green, 2:Yellow, 3:Red, 0:All OFF)");
}

void loop() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');  // 한 줄 단위로 읽기
    input.trim();                                 // \r, 공백 제거
    if (input.length() == 0) return;              // 빈 입력 무시

    Serial.print("Input: ");
    Serial.println(input);

    if (input == "1") {
      allOff();
      digitalWrite(GREEN_LED, HIGH);
      Serial.println("Green LED ON");
    } else if (input == "2") {
      allOff();
      digitalWrite(YELLOW_LED, HIGH);
      Serial.println("Yellow LED ON");
    } else if (input == "3") {
      allOff();
      digitalWrite(RED_LED, HIGH);
      Serial.println("Red LED ON");
    } else if (input == "0") {
      allOff();
      Serial.println("All LED OFF");
    } else {
      Serial.println("Invalid data!");
    }
  }
}
