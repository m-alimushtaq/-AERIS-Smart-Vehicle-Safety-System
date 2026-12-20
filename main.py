
import serial
import time


# ==========================================
# AERIS - Smart Vehicle Gas Detection System
# Python OOP Integration
# ==========================================


# CLASS 1: Arduino Serial Connection


class ArduinoConnection:

    def __init__(self, port, baudrate):



        self.connected = True
        self.last_data_time = time.time()
        self.received_data = False

        # Sensor Warm-up Status
        self.warming_up = True
        self.system_ready = False

        self.arduino = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=0.1
        )

        self.connected = True
        self.last_data_time = time.time()
        self.received_data = False

        print("AERIS: Connecting to Arduino...")

        time.sleep(2)

        print("AERIS: Connected successfully!")
        print("Waiting for sensor data...\n")


    def connection_lost(self):

        if self.connected:

            self.connected = False

            print("\nCONNECTION LOST!")
            print("AERIS: Arduino disconnected.")




    def read_sensor_data(self):

        if not self.connected:
            return None

        try:

            if self.arduino.in_waiting > 0:

                data = self.arduino.readline().decode(
                    "utf-8",
                    errors="ignore"
                ).strip()

                # Sensor Warm-up
                if data == "WARMUP":

                    if not self.warming_up:
                        self.warming_up = True
                        self.system_ready = False

                    return None

                # System Ready
                elif data == "READY":

                    self.warming_up = False
                    self.system_ready = True

                    print("AERIS: Sensor warm-up completed!")

                    return None


                # elif data == "READY":
                #     print("READY SIGNAL RECEIVED!")

                #     self.warming_up = False
                #     self.system_ready = True

                #     print("AERIS: Sensor warm-up completed!")
                #     return None

                # Sensor Data
                elif data.startswith("DATA,"):

                    values = data.split(",")

                    if len(values) == 4:

                        mq135 = int(values[1])
                        mq7 = int(values[2])
                        mq4 = int(values[3])

                        self.last_data_time = time.time()
                        self.received_data = True

                        return mq135, mq7, mq4

                # Other Arduino Messages
                else:
                    if data:
                        print("Arduino:", data)

            # 3-second timeout
            if (
                self.received_data
                and time.time() - self.last_data_time >= 3
            ):

                self.connection_lost()

            return None

        except (serial.SerialException, OSError, ValueError):

            self.connection_lost()
            return None




    def send_status(self, risk):

        if not self.connected:
            return

        try:

            command = f"STATUS,{risk}\n"

            self.arduino.write(command.encode("utf-8"))

        except (serial.SerialException, OSError):

            self.connection_lost()


    def close_connection(self):

        try:

            if self.arduino.is_open:
                self.arduino.close()

            print("AERIS: Arduino connection closed.")

        except (serial.SerialException, OSError):

            print("AERIS: Serial connection already disconnected.")


    

# ==========================================
# CLASS 2: Risk Classification
# ==========================================

class RiskClassifier:

    def classify_risk(self, mq135, mq7, mq4):

        # EXTREME DANGER
        if mq135 >= 700 or mq7 >= 530 or mq4 >= 850:
            return "EXTREME_DANGER"

        # DANGER
        elif mq135 >= 550 or mq7 >= 460 or mq4 >= 700:
            return "DANGER"

        # SLIGHT DANGER
        elif mq135 >= 420 or mq7 >= 360 or mq4 >= 550:
            return "SLIGHT_DANGER"

        # NORMAL
        elif mq135 >= 280 or mq7 >= 230 or mq4 >= 450:
            return "NORMAL"

        # SAFE
        else:
            return "SAFE"


# ==========================================
# CLASS 3: Main AERIS System
# ==========================================

class AERIS:

    def __init__(self):

        self.connection = ArduinoConnection("COM3", 9600)

        self.classifier = RiskClassifier()


    def run(self):

        try:

            while self.connection.connected:

                sensor_data = self.connection.read_sensor_data()

                if sensor_data is not None:

                    mq135, mq7, mq4 = sensor_data

                    print("MQ135:", mq135,
                          "| MQ7:", mq7,
                          "| MQ4:", mq4)

                    # Classify Risk
                    risk = self.classifier.classify_risk(
                        mq135, mq7, mq4
                    )

                    # Send Risk Status to Arduino
                    self.connection.send_status(risk)

                    print("Risk Level:", risk)
                    print("------------------------")

                else:
                    time.sleep(0.01)


        except KeyboardInterrupt:

            print("\nAERIS: System stopped by user.")

        finally:

            self.connection.close_connection()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    aeris = AERIS()

    aeris.run()
