# Câmara Fria Inteligente – T1 IoT

Projeto da disciplina **IoT – Internet das Coisas** (Desenvolvimento de Software Multiplataforma, Fatec Franca), com o prof. Marcio Maestrelo Funes.
Aluno: **André Guerra Santos**.

Sistema para monitorar e controlar uma câmara fria (alimentos, vacinas e medicamentos), prototipado no **Wokwi** com **ESP32**. Os dados vão para o **Blynk IoT** por **MQTT**.

📄 Relatório completo: [Relatorio_Camara_Fria_IoT.pdf](Relatorio_Camara_Fria_IoT.pdf)

![Circuito no Wokwi](prints/wokwi_circuito.jpg)

## Como funciona

| Tipo | Componente | Função |
|---|---|---|
| Sensor | DHT22 (GPIO15) | Temperatura e umidade da câmara |
| Sensor | Chave deslizante (GPIO4) | Porta aberta ou fechada |
| Atuador automático | Relé (GPIO26) | Compressor. Liga acima de setpoint + 1 °C e desliga abaixo de setpoint − 1 °C (histerese) |
| Atuador automático | Buzzer (GPIO27) | Alarme acima de 10 °C ou com a porta aberta por mais de 20 s |
| Atuador manual | LED (GPIO18) | Luz interna, ligada pelo botão no Blynk |

## Tópicos MQTT

O ESP32 usa a biblioteca **PubSubClient** e se conecta ao broker do Blynk (`ny3.blynk.cloud:1883`, usuário `device`, senha = Auth Token).

| Tópico | Sentido | Finalidade |
|---|---|---|
| `ds/Temperatura` | ESP32 → Blynk | Temperatura (°C) |
| `ds/Umidade` | ESP32 → Blynk | Umidade (%) |
| `ds/Porta` | ESP32 → Blynk | Porta aberta (1) ou fechada (0) |
| `ds/Compressor` | ESP32 → Blynk | Estado do compressor |
| `ds/Alarme` | ESP32 → Blynk | Estado do alarme |
| `downlink/ds/Luz` | Blynk → ESP32 | Controle manual da luz interna |
| `downlink/ds/Setpoint` | Blynk → ESP32 | Temperatura alvo |
| `get/ds` | ESP32 → Blynk | Pede os últimos valores ao conectar |

![Dashboard Blynk](prints/blynk_dashboard.jpg)

## Arquivos

- `sketch.ino`: firmware do ESP32
- `diagram.json`: circuito do Wokwi
- `libraries.txt`: bibliotecas (PubSubClient, DHT sensor library for ESPx)
- `prints/`: prints do Wokwi e do Blynk
- `gerar_relatorio.py`: script que gera o relatório em PDF

## Rodando

1. Crie um projeto ESP32 no [Wokwi](https://wokwi.com) e cole `sketch.ino`, `diagram.json` e `libraries.txt`.
2. No Blynk, crie um template com os datastreams Temperatura (V0), Umidade (V1), Porta (V2), Compressor (V3), Luz (V4), Alarme (V5) e Setpoint (V6), e depois crie um dispositivo.
3. Coloque o Auth Token do dispositivo em `BLYNK_AUTH_TOKEN`. Se a sua conta Blynk usar outro servidor regional, ajuste `MQTT_SERVER`.
4. Inicie a simulação.
