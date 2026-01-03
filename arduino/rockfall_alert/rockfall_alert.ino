
int ledPin = 8;     // External LED
int buzzerPin = 9; // Buzzer

void setup() {
  Serial.begin(9600); // Standard serial communication
  pinMode(LED_BUILTIN, OUTPUT); // Built-in LED (Pin 13)
  pinMode(ledPin, OUTPUT);
  pinMode(buzzerPin, OUTPUT);
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    
    if (command == '1') {
      // Turn ON LED and buzzer
      digitalWrite(LED_BUILTIN, HIGH);
      digitalWrite(ledPin, HIGH);
      digitalWrite(buzzerPin, HIGH);
    } 
    else if (command == '0') {
      // Turn OFF LED and buzzer
      digitalWrite(LED_BUILTIN, LOW);
      digitalWrite(ledPin, LOW);
      digitalWrite(buzzerPin, LOW);
    }
  }
}
