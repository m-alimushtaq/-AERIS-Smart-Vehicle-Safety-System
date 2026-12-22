# -AERIS-Smart-Vehicle-Safety-System

# AERIS – Smart Vehicle Gas Detection System

AERIS is an Arduino and Python-based project that detects harmful gases and monitors air quality using gas sensors. It displays live readings, graphs, risk levels, and voice alerts.

## Hardware
- Arduino Uno
- MQ-135, MQ-7 and MQ-4 Gas Sensors
- LEDs and Buzzer

## Technologies
- Python
- C++ (Arduino IDE)
- Tkinter
- Matplotlib
- PySerial
- pyttsx3

## Project Files
- `main.py` – Arduino communication and risk classification.
- `dashboard.py` – GUI dashboard and live graphs.
- `voice_assistant.py` – Voice alerts.
- `requirements.txt` – Required Python libraries.
- Arduino Code – Sensor readings and hardware control.

## Setup Instructions

**1. Clone the Repository**
```bash
git clone YOUR_REPOSITORY_LINK
```

**2. Install Dependencies**
```bash
pip install -r requirements.txt
```

**3. Connect Arduino**
- Connect Arduino Uno through USB.
- Select the correct COM port in `dashboard.py`.
- Upload the Arduino code using Arduino IDE.

**4. Run the Project**
```bash
python dashboard.py
```

## Risk Levels
- SAFE
- NORMAL
- SLIGHT DANGER
- DANGER
- EXTREME DANGER

## Developers
- M. Ali Mushtaq
- Awais Raja

**Note:** This project is developed for academic purposes.
