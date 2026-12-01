/*
 * Camara Fria Inteligente - Projeto IoT (Wokwi + Blynk via MQTT)
 *
 * Sensores : DHT22 (temperatura/umidade) + chave deslizante (sensor de porta)
 * Atuadores: Rele (compressor - AUTOMATICO por regra de negocio)
 *            Buzzer (alarme - AUTOMATICO)
 *            LED (luz interna - MANUAL pelo dashboard Blynk)
 *
 * Comunicacao: MQTT direto com o broker do Blynk (Blynk.Cloud MQTT API)
 *   Publica  : ds/Temperatura, ds/Umidade, ds/Porta, ds/Compressor, ds/Alarme
 *   Assina   : downlink/ds/Luz, downlink/ds/Setpoint
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include "DHTesp.h"

// ======================= Configuracao Blynk ========================
#define BLYNK_TEMPLATE_ID   "TMPL2vw0qUZlp"
#define BLYNK_TEMPLATE_NAME "Camara Fria"
#define BLYNK_AUTH_TOKEN    "COLE_AQUI_O_AUTH_TOKEN"   // <-- cole o token do dispositivo

const char* WIFI_SSID   = "Wokwi-GUEST";
const char* WIFI_PASS   = "";
const char* MQTT_SERVER = "ny3.blynk.cloud";   // servidor da sua conta Blynk
const int   MQTT_PORT   = 1883;
const char* MQTT_USER   = "device";            // usuario fixo da API MQTT do Blynk

// ======================= Pinos =====================================
const int PIN_DHT    = 15;  // DHT22 (dados)
const int PIN_PORTA  = 4;   // chave deslizante: HIGH = porta aberta
const int PIN_RELE   = 26;  // rele do compressor
const int PIN_BUZZER = 27;  // buzzer de alarme
const int PIN_LUZ    = 18;  // LED da luz interna

// ======================= Regras de negocio =========================
float setpoint = 5.0;                         // temperatura alvo (C), ajustavel no Blynk
const float HISTERESE          = 1.0;         // liga em SP+1, desliga em SP-1
const float TEMP_CRITICA       = 10.0;        // acima disso o alarme dispara
const unsigned long PORTA_MAX_MS = 20000;     // porta aberta por mais de 20 s = alarme
const unsigned long INTERVALO_ENVIO = 2000;   // envia sensores a cada 2 s

// ======================= Estado ====================================
WiFiClient   wifiClient;
PubSubClient mqtt(wifiClient);
DHTesp       dht;

bool compressorLigado = false;
bool alarmeAtivo      = false;
bool luzLigada        = false;
bool portaAberta      = false;
unsigned long portaAbertaDesde = 0;
unsigned long ultimoEnvio      = 0;

// ---------------------------------------------------------------
void publicar(const char* datastream, const String& valor) {
  String topico = String("ds/") + datastream;
  mqtt.publish(topico.c_str(), valor.c_str());
}

// Comandos que chegam do dashboard (downlink)
void aoReceberMensagem(char* topic, byte* payload, unsigned int len) {
  String topico = String(topic);
  String valor;
  for (unsigned int i = 0; i < len; i++) valor += (char)payload[i];

  Serial.printf("<- MQTT %s = %s\n", topic, valor.c_str());

  if (topico == "downlink/ds/Luz") {            // ATUADOR MANUAL
    luzLigada = (valor.toInt() == 1);
    digitalWrite(PIN_LUZ, luzLigada ? HIGH : LOW);
    Serial.printf("   Luz interna %s (comando do dashboard)\n", luzLigada ? "LIGADA" : "DESLIGADA");
  } else if (topico == "downlink/ds/Setpoint") {
    setpoint = valor.toFloat();
    Serial.printf("   Novo setpoint: %.1f C\n", setpoint);
  }
}

void conectarWiFi() {
  Serial.print("Conectando ao Wi-Fi");
  WiFi.begin(WIFI_SSID, WIFI_PASS, 6);
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.println(" OK");
}

void conectarMQTT() {
  while (!mqtt.connected()) {
    Serial.print("Conectando ao broker MQTT do Blynk... ");
    String clientId = "camara-fria-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(clientId.c_str(), MQTT_USER, BLYNK_AUTH_TOKEN)) {
      Serial.println("conectado!");
      mqtt.subscribe("downlink/#");
      // pede ao Blynk os ultimos valores dos controles do dashboard
      mqtt.publish("get/ds", "Luz,Setpoint");
    } else {
      Serial.printf("falhou (rc=%d), tentando em 3 s\n", mqtt.state());
      delay(3000);
    }
  }
}

// REGRA DE NEGOCIO 1: controle automatico do compressor com histerese
void regraCompressor(float temp) {
  bool anterior = compressorLigado;
  if (temp > setpoint + HISTERESE)      compressorLigado = true;
  else if (temp < setpoint - HISTERESE) compressorLigado = false;

  digitalWrite(PIN_RELE, compressorLigado ? HIGH : LOW);
  if (compressorLigado != anterior) {
    Serial.printf("   Compressor %s automaticamente (T=%.1f, SP=%.1f)\n",
                  compressorLigado ? "LIGADO" : "DESLIGADO", temp, setpoint);
  }
}

// REGRA DE NEGOCIO 2: alarme por porta aberta demais ou temperatura critica
void regraAlarme(float temp) {
  bool portaTempoExcedido = portaAberta && (millis() - portaAbertaDesde > PORTA_MAX_MS);
  bool anterior = alarmeAtivo;
  alarmeAtivo = portaTempoExcedido || (temp > TEMP_CRITICA);

  if (alarmeAtivo) tone(PIN_BUZZER, 1000);
  else             noTone(PIN_BUZZER);

  if (alarmeAtivo != anterior) {
    Serial.printf("   ALARME %s (porta>20s=%d, temp>%.0fC=%d)\n",
                  alarmeAtivo ? "ATIVADO" : "desativado",
                  portaTempoExcedido, TEMP_CRITICA, temp > TEMP_CRITICA);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_PORTA, INPUT);
  pinMode(PIN_RELE, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_LUZ, OUTPUT);
  dht.setup(PIN_DHT, DHTesp::DHT22);

  conectarWiFi();
  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  mqtt.setCallback(aoReceberMensagem);
  mqtt.setKeepAlive(45);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) conectarWiFi();
  if (!mqtt.connected()) conectarMQTT();
  mqtt.loop();

  // sensor de porta (com marcacao de quando abriu)
  bool porta = digitalRead(PIN_PORTA) == HIGH;
  if (porta && !portaAberta) portaAbertaDesde = millis();
  portaAberta = porta;

  if (millis() - ultimoEnvio >= INTERVALO_ENVIO) {
    ultimoEnvio = millis();

    TempAndHumidity dados = dht.getTempAndHumidity();
    if (isnan(dados.temperature) || isnan(dados.humidity)) {
      Serial.println("Falha na leitura do DHT22");
      return;
    }

    regraCompressor(dados.temperature);
    regraAlarme(dados.temperature);

    publicar("Temperatura", String(dados.temperature, 1));
    publicar("Umidade",     String(dados.humidity, 1));
    publicar("Porta",       portaAberta ? "1" : "0");
    publicar("Compressor",  compressorLigado ? "1" : "0");
    publicar("Alarme",      alarmeAtivo ? "1" : "0");

    Serial.printf("-> T=%.1fC U=%.1f%% Porta=%s Compressor=%s Alarme=%s Luz=%s SP=%.1f\n",
                  dados.temperature, dados.humidity,
                  portaAberta ? "ABERTA" : "fechada",
                  compressorLigado ? "ON" : "off",
                  alarmeAtivo ? "ON" : "off",
                  luzLigada ? "ON" : "off", setpoint);
  }
}
