// ============================================================
// smart_bin.ino — ESP32 + HC-SR04 Smart Bin Firmware
// SIMULATE AT: https://wokwi.com
// INTERVIEW TIP: "HC-SR04: TRIG pulse → ultrasonic burst →
//                 ECHO pin HIGH for return time.
//                 Distance = (pulseIn(ECHO) × 0.034) / 2"
// ============================================================

#include <WiFi.h>
#include <PubSubClient.h>

#define TRIG_PIN   5
#define ECHO_PIN   18
#define BUZZER_PIN 26
#define LED_GREEN  14
#define LED_YELLOW 27
#define LED_RED    25

const char* WIFI_SSID   = "YOUR_WIFI_SSID";
const char* WIFI_PASS   = "YOUR_WIFI_PASS";
const char* MQTT_SERVER = "broker.hivemq.com";
const char* BIN_ID      = "bin_01";

// Bin configuration
const float BIN_DEPTH_CM   = 60.0;  // total bin height
const float WARN_THRESHOLD = 60.0;  // % — yellow warning
const float FULL_THRESHOLD = 80.0;  // % — red alert + buzzer

WiFiClient   espClient;
PubSubClient mqtt(espClient);

float measureDistance() {
  // Send 10µs trigger pulse
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  // Measure echo pulse width → convert to distance
  long duration = pulseIn(ECHO_PIN, HIGH, 30000); // 30ms timeout
  return (duration * 0.034) / 2.0;
}

float calcFillPct(float distance) {
  // INTERVIEW TIP: "Fill % = ((depth - distance) / depth) × 100
  //                 When bin empty: distance ≈ depth → 0%
  //                 When bin full:  distance ≈ 0     → 100%"
  if (distance <= 0 || distance > BIN_DEPTH_CM) return 0;
  return ((BIN_DEPTH_CM - distance) / BIN_DEPTH_CM) * 100.0;
}

void setIndicator(float fillPct) {
  digitalWrite(LED_GREEN,  LOW);
  digitalWrite(LED_YELLOW, LOW);
  digitalWrite(LED_RED,    LOW);
  digitalWrite(BUZZER_PIN, LOW);

  if (fillPct >= FULL_THRESHOLD) {
    digitalWrite(LED_RED,    HIGH);
    digitalWrite(BUZZER_PIN, HIGH);  // alarm when full
  } else if (fillPct >= WARN_THRESHOLD) {
    digitalWrite(LED_YELLOW, HIGH);
  } else {
    digitalWrite(LED_GREEN,  HIGH);
  }
}

void reconnectMQTT() {
  while (!mqtt.connected()) {
    String clientId = "SmartBin_" + String(BIN_ID);
    if (mqtt.connect(clientId.c_str()))
      Serial.println("MQTT Connected");
    else
      delay(3000);
  }
}

void setup() {
  Serial.begin(115200);

  pinMode(TRIG_PIN,   OUTPUT);
  pinMode(ECHO_PIN,   INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_GREEN,  OUTPUT);
  pinMode(LED_YELLOW, OUTPUT);
  pinMode(LED_RED,    OUTPUT);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500); Serial.print(".");
  }
  Serial.println("\nWiFi Connected: " + WiFi.localIP().toString());

  mqtt.setServer(MQTT_SERVER, 1883);
}

void loop() {
  if (!mqtt.connected()) reconnectMQTT();
  mqtt.loop();

  float distance = measureDistance();
  float fillPct  = calcFillPct(distance);

  // Determine status
  String status;
  if      (fillPct >= 95) status = "CRITICAL";
  else if (fillPct >= 80) status = "FULL";
  else if (fillPct >= 60) status = "HALF FULL";
  else if (fillPct >= 20) status = "MODERATE";
  else                    status = "EMPTY";

  // Set LED/buzzer
  setIndicator(fillPct);

  // Build JSON payload
  char payload[256];
  snprintf(payload, sizeof(payload),
    "{\"bin_id\":\"%s\",\"distance\":%.1f,\"fill_pct\":%.1f,\"status\":\"%s\"}",
    BIN_ID, distance, fillPct, status.c_str()
  );

  // Publish to MQTT topic: smartbin/{bin_id}/data
  String topic = "smartbin/" + String(BIN_ID) + "/data";
  mqtt.publish(topic.c_str(), payload);

  // Send alert if full
  if (fillPct >= FULL_THRESHOLD) {
    String alertTopic = "smartbin/" + String(BIN_ID) + "/alert";
    mqtt.publish(alertTopic.c_str(), "BIN FULL — Schedule Collection");
  }

  Serial.printf("Distance: %.1fcm | Fill: %.1f%% | Status: %s\n",
    distance, fillPct, status.c_str());

  delay(5000);
}