
#include <Arduino.h>
#include <string.h>


// ==========================================
// AERIS - Arduino Firmware
// Smart Vehicle Gas Detection and Safety
// ==========================================

// -------- SENSOR PINS --------

const int MQ135_PIN = A0;
const int MQ7_PIN   = A1;
const int MQ4_PIN   = A2;


// -------- SERIAL RECEIVE BUFFER --------

char receivedData[40];
byte dataIndex = 0;

// -------- LED AND BUZZER PINS --------

const int LED1 = 2;
const int LED2 = 3;
const int LED3 = 4;
const int LED4 = 5;
const int LED5 = 6;

const int RED_LED   = 7;
const int BUZZER    = 8;
const int GREEN_LED = 9;


// -------- SENSOR READINGS --------

int mq135Value = 0;
int mq7Value   = 0;
int mq4Value   = 0;


// -------- RISK LEVELS --------

enum RiskLevel {
  SAFE,
  NORMAL,
  SLIGHT_DANGER,
  DANGER,
  EXTREME_DANGER
};

RiskLevel currentRisk = SAFE;


// -------- COMMUNICATION --------

unsigned long lastPythonMessage = 0;

const unsigned long COMM_TIMEOUT = 3000;


// -------- BUZZER TIMING --------

unsigned long lastBuzzerTime = 0;

const unsigned long BUZZER_INTERVAL = 25000;
const unsigned long BUZZER_DURATION = 2000;

bool slightBuzzerActive = false;
unsigned long slightBuzzerStart = 0;

bool slightModeStarted = false;


// -------- SYSTEM SETTINGS --------

bool pythonConnected = false;
bool systemReady = false;
bool connectionLost = false;
bool everConnected = false;

// -------- SENSOR DATA TIMING --------

unsigned long lastSensorSend = 0;
const unsigned long SENSOR_INTERVAL = 500;



// -------- SENSOR WARM-UP --------

//   (ACTUAL)   const unsigned long WARMUP_DURATION = 240000;
const unsigned long WARMUP_DURATION = 10000;

unsigned long startupTime = 0;

bool readyMessageSent = false;




void setup()
{
    // Start Serial Communication
    Serial.begin(9600);

    // Sensor Pins
    pinMode(MQ135_PIN, INPUT);
    pinMode(MQ7_PIN, INPUT);
    pinMode(MQ4_PIN, INPUT);

    // LED Pins
    pinMode(LED1, OUTPUT);
    pinMode(LED2, OUTPUT);
    pinMode(LED3, OUTPUT);
    pinMode(LED4, OUTPUT);
    pinMode(LED5, OUTPUT);

    pinMode(RED_LED, OUTPUT);
    pinMode(GREEN_LED, OUTPUT);

    // Buzzer
    pinMode(BUZZER, OUTPUT);

    // Initial Output State
    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(BUZZER, LOW);

    digitalWrite(LED1, LOW);
    digitalWrite(LED2, LOW);
    digitalWrite(LED3, LOW);
    digitalWrite(LED4, LOW);
    digitalWrite(LED5, LOW);

    lastPythonMessage = millis();

    startupTime = millis();

    Serial.println("AERIS SYSTEM STARTED");
}


void readSensors()
{
    mq135Value = analogRead(MQ135_PIN);
    mq7Value = analogRead(MQ7_PIN);
    mq4Value = analogRead(MQ4_PIN);
}


void sendSensorData()
{
    Serial.print("DATA,");

    Serial.print(mq135Value);
    Serial.print(",");

    Serial.print(mq7Value);
    Serial.print(",");

    Serial.println(mq4Value);
}



void processPythonCommand(char *command)
{
    if (strcmp(command, "STATUS,SAFE") == 0)
    {
        currentRisk = SAFE;
    }
    else if (strcmp(command, "STATUS,NORMAL") == 0)
    {
        currentRisk = NORMAL;
    }
    else if (strcmp(command, "STATUS,SLIGHT_DANGER") == 0)
    {
        currentRisk = SLIGHT_DANGER;
    }
    else if (strcmp(command, "STATUS,DANGER") == 0)
    {
        currentRisk = DANGER;
    }
    else if (strcmp(command, "STATUS,EXTREME_DANGER") == 0)
    {
        currentRisk = EXTREME_DANGER;
    }
    else
    {
        return;
    }

   if (connectionLost)
    {
        Serial.println("CONNECTION RESTORED!");

        slightBuzzerActive = false;
        slightModeStarted = false;
        digitalWrite(BUZZER, LOW);
    }

    lastPythonMessage = millis();
    pythonConnected = true;
    everConnected = true;
    connectionLost = false;

   
}


void receivePythonData()
{
    while (Serial.available() > 0)
    {
        char incomingChar = Serial.read();

        if (incomingChar == '\n')
        {
            receivedData[dataIndex] = '\0';

            processPythonCommand(receivedData);

            dataIndex = 0;
        }
        else if (incomingChar != '\r')
        {
            if (dataIndex < sizeof(receivedData) - 1)
            {
                receivedData[dataIndex++] = incomingChar;
            }
            else
            {
                dataIndex = 0;
            }
        }
    }
}


void controlLEDs(int ledCount, bool greenState, bool redState)
{
    digitalWrite(LED1, ledCount >= 1 ? HIGH : LOW);
    digitalWrite(LED2, ledCount >= 2 ? HIGH : LOW);
    digitalWrite(LED3, ledCount >= 3 ? HIGH : LOW);
    digitalWrite(LED4, ledCount >= 4 ? HIGH : LOW);
    digitalWrite(LED5, ledCount >= 5 ? HIGH : LOW);

    digitalWrite(GREEN_LED, greenState ? HIGH : LOW);
    digitalWrite(RED_LED, redState ? HIGH : LOW);
}



void controlRiskOutputs()
{

    // Connection loss warning
    if (connectionLost && currentRisk <= SLIGHT_DANGER)
    {
        controlLEDs(3, true, true);

        if (!slightModeStarted)
        {
            slightModeStarted = true;
            lastBuzzerTime = millis();
        }

        if (!slightBuzzerActive &&
            millis() - lastBuzzerTime >= BUZZER_INTERVAL)
        {
            digitalWrite(BUZZER, HIGH);
            slightBuzzerActive = true;
            slightBuzzerStart = millis();
            lastBuzzerTime = millis();
        }

        if (slightBuzzerActive &&
            millis() - slightBuzzerStart >= BUZZER_DURATION)
        {
            digitalWrite(BUZZER, LOW);
            slightBuzzerActive = false;
        }

        return;
    }

    switch (currentRisk)
    {
        case SAFE:
            controlLEDs(1, true, false);
            digitalWrite(BUZZER, LOW);
            slightBuzzerActive = false;
            slightModeStarted = false;
            break;

        case NORMAL:
            controlLEDs(2, true, false);
            digitalWrite(BUZZER, LOW);
            slightBuzzerActive = false;
            slightModeStarted = false;
            break;

        case SLIGHT_DANGER:
            controlLEDs(3, true, true);

            if (!slightModeStarted)
            {
                slightModeStarted = true;
                lastBuzzerTime = millis();
            }

            if (!slightBuzzerActive &&
                millis() - lastBuzzerTime >= BUZZER_INTERVAL)
            {
                digitalWrite(BUZZER, HIGH);
                slightBuzzerActive = true;
                slightBuzzerStart = millis();
                lastBuzzerTime = millis();
            }

            if (slightBuzzerActive &&
                millis() - slightBuzzerStart >= BUZZER_DURATION)
            {
                digitalWrite(BUZZER, LOW);
                slightBuzzerActive = false;
            }
            break;

            

        case DANGER:
            controlLEDs(4, false, true);
            digitalWrite(BUZZER, HIGH);
            slightBuzzerActive = false;
            slightModeStarted = false;
            break;

        case EXTREME_DANGER:
            controlLEDs(5, false, true);
            digitalWrite(BUZZER, HIGH);
            slightBuzzerActive = false;
            slightModeStarted = false;
            break;
    }
}



void loop()
{
    // Receive commands from Python
    receivePythonData();

    // Sensor warm-up period
    if (millis() - startupTime < WARMUP_DURATION)
    {
        controlLEDs(2, true, false);
        digitalWrite(BUZZER, LOW);

        return;
    }

    if (!readyMessageSent)
    {
        Serial.println("READY");
        readyMessageSent = true;
    }

    systemReady = true;

    // Read sensors
    readSensors();


    // Send sensor data every 500 ms
    if (millis() - lastSensorSend >= SENSOR_INTERVAL)
    {
        sendSensorData();
        lastSensorSend = millis();
    }

    // Check Python connection timeout
    if (everConnected && pythonConnected &&
        millis() - lastPythonMessage >= COMM_TIMEOUT)
    {
        pythonConnected = false;
        connectionLost = true;

        Serial.println("CONNECTION DISTURBED!");

        Serial.print("Last MQ135: ");
        Serial.println(mq135Value);

        Serial.print("Last MQ7: ");
        Serial.println(mq7Value);

        Serial.print("Last MQ4: ");
        Serial.println(mq4Value);
    }

    // Control LEDs and buzzer
    controlRiskOutputs();
}




