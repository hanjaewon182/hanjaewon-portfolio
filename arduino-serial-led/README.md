# 💡 Arduino Serial LED Control

> PC에서 시리얼 모니터로 보낸 값에 따라 아두이노 LED를 켜고 끄는 실습 2개

- **과목**: 아두이노 실습
- **작성일**: 2026.10.28
- **사용 보드**: Arduino UNO

---

## 1. 프로젝트 소개

| 실습 | 내용 | 입력 → 동작 |
|------|------|------------|
| [실습 1. LED 제어](lab1_led_control/lab1_led_control.ino) | LED 1개 켜고 끄기 | `1` ON · `0` OFF · 그 외 `Invalid data!` |
| [실습 2. LED 신호등](lab2_traffic_light/lab2_traffic_light.ino) | 초록·노랑·빨강 LED 신호등 | `1` 초록 · `2` 노랑 · `3` 빨강 · `0` 전부 OFF · 그 외 `Invalid data!` |

### 준비물
| 부품 | 실습 1 | 실습 2 |
|------|:-----:|:-----:|
| 아두이노 UNO + USB 케이블 | 1 | 1 |
| 브레드보드 | 1 | 1 |
| LED | 1 | 3 (초록·노랑·빨강) |
| 330Ω 저항 | 1 | 3 |
| 점퍼 와이어 | 3 | 적당량 |

### 회로
- **실습 1**: D13 → 330Ω 저항 → LED 애노드(+, 긴 다리) → 캐소드(−, 짧은 다리) → GND
- **실습 2**: 초록 D11 · 노랑 D12 · 빨강 D13, 각 핀 → 330Ω 저항 → LED → GND 레일(공통) → 아두이노 GND

<!-- 회로 사진: docs/ 폴더에 넣고 ![회로](docs/circuit.jpg) 로 첨부 -->

---

## 2. 실행 방법

1. [Arduino IDE](https://www.arduino.cc/en/software)를 설치합니다.
2. 이 저장소를 내려받습니다.
   ```bash
   git clone https://github.com/hanjaewon182/hanjaewon-portfolio.git
   cd hanjaewon-portfolio/arduino-serial-led
   ```
3. `lab1_led_control/lab1_led_control.ino` 또는 `lab2_traffic_light/lab2_traffic_light.ino`를 엽니다.
4. **도구 → 보드**에서 `Arduino Uno`, **도구 → 포트**에서 연결된 포트를 고르고 업로드합니다.
5. **시리얼 모니터**를 열고 `9600 baud`, 줄 끝 `새 줄(Newline)`로 설정합니다.
6. `0`~`3`을 입력하고 Enter를 누릅니다.

### 실행 결과 (실습 2)
```
Input: 1
Green LED ON
Input: 7
Invalid data!
Input: 0
All LED OFF
```

---

## 3. 내가 한 부분 중 중요하게 생각한 부분

> 회로 구성, 코드 작성, 실험과 보고서 작성을 모두 직접 했습니다.

### 3.1 한 줄 단위 입력 처리 — `readStringUntil('\n')` + `trim()`
```cpp
String input = Serial.readStringUntil('\n');  // 한 줄 단위로 읽기
input.trim();                                 // \r, 공백 제거
if (input.length() == 0) return;              // 빈 입력 무시
```
- **문제**: 처음에 `Serial.read()`로 한 글자씩 읽으면, 시리얼 모니터가 같이 보내는 줄바꿈 문자(`\n`)까지 "임의의 값"으로 처리되어 `Invalid data!`가 한 번 더 출력됐습니다.
- **해결**: 입력을 Enter 단위로 한 줄씩 읽고 `trim()`으로 `\r`과 공백을 지웠습니다. 그 결과 줄 끝 설정이 "Both NL & CR"이어도 정상 동작하고, `12`, `abc`처럼 여러 글자 입력도 한 번에 판별할 수 있게 됐습니다.

### 3.2 신호등처럼 하나만 켜기 — `allOff()`
```cpp
void allOff() {
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(YELLOW_LED, LOW);
  digitalWrite(RED_LED, LOW);
}
```
새 LED를 켜기 전에 항상 `allOff()`를 먼저 불러서, 실제 신호등처럼 **한 번에 하나의 신호만** 켜지게 했습니다. 잘못된 입력에서는 LED 상태를 바꾸지 않고 이전 상태를 유지합니다.

### 3.3 330Ω 저항
LED에 흐르는 전류를 약 10mA로 제한해서 LED와 아두이노 핀을 보호합니다.

---

## 4. 느낀 점 및 향후 수정할 부분

### 느낀 점
- 시리얼 통신으로 PC에서 보낸 문자 데이터로 아두이노 출력을 실시간 제어할 수 있다는 것을 확인했습니다.
- 눈에 보이지 않는 줄바꿈 문자 때문에 생긴 오류를 찾으면서, 입력 데이터를 정리하는 과정이 중요하다는 것을 배웠습니다.

### 향후 수정할 부분
- [ ] `millis()`를 이용한 자동 신호등 모드 (초록 → 노랑 → 빨강 반복)
- [ ] 버튼 입력으로 보행자 신호 추가
- [ ] `if / else if` 대신 `switch`나 배열로 핀을 관리해 LED 개수가 늘어도 코드가 짧게 유지되도록 정리

---

## 5. 기타

### 디렉터리 구조
```
arduino-serial-led/
├── lab1_led_control/
│   └── lab1_led_control.ino     # 실습 1: LED 1개 ON/OFF
├── lab2_traffic_light/
│   └── lab2_traffic_light.ino   # 실습 2: LED 신호등
└── README.md
```
Arduino IDE는 `.ino` 파일이 같은 이름의 폴더 안에 있어야 열 수 있어서, 실습마다 폴더를 따로 나눴습니다.

### 참고
- [Arduino Serial 레퍼런스](https://docs.arduino.cc/language-reference/en/functions/communication/serial/)
