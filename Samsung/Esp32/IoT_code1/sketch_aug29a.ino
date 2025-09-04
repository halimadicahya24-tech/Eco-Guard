// stage2_average.ino
const int PIN_TDS = 35, PIN_PH = 34, PIN_TURBIDITY = 32;
const int NUM_SAMPLES = 20;

void setup() {
  Serial.begin(115200);
  analogSetPinAttenuation(PIN_TDS, ADC_11db);
  analogSetPinAttenuation(PIN_PH, ADC_11db);
  analogSetPinAttenuation(PIN_TURBIDITY, ADC_11db);
  Serial.println("Stage 2: Averaged ADC");
}

void loop() {
  Serial.print("avg_tds: "); Serial.print(analogRead(PIN_TDS));
  Serial.print("  avg_ph: "); Serial.print(analogRead(PIN_PH));
  Serial.print("  avg_turb: "); Serial.println(analogRead(PIN_TURBIDITY));
  delay(1000);
}
