// 실습 1. 시리얼 통신으로 LED 제어하기
// 1 → LED ON / 0 → LED OFF / 그 외 → "Invalid data!" 출력

const int LED_PIN = 13;

void setup() {
  Serial.begin(9600);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.println("Enter 1 (LED ON) or 0 (LED OFF)");
}

void loop() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');  // 한 줄 단위로 읽기
    input.trim();                                 // \r, 공백 제거
    if (input.length() == 0) return;              // 빈 입력 무시

    Serial.print("Input: ");
    Serial.println(input);

    if (input == "1") {
      digitalWrite(LED_PIN, HIGH);
      Serial.println("LED ON");
    } else if (input == "0") {
      digitalWrite(LED_PIN, LOW);
      Serial.println("LED OFF");
    } else {
      Serial.println("Invalid data!");
    }
  }
}
