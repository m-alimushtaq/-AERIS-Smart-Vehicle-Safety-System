from voice_assistant import VoiceAssistant

import time
import tkinter as tk
from collections import deque

import matplotlib
matplotlib.use("TkAgg")

from matplotlib.ticker import FuncFormatter
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from main import ArduinoConnection, RiskClassifier


class RoundedFrame(tk.Canvas):
    """Canvas-based rounded panel with a normal Tkinter frame inside."""

    def __init__(
        self,
        parent,
        background,
        panel_color,
        border_color,
        radius=22,
        border_width=2,
        **kwargs
    ):
        super().__init__(
            parent,
            bg=background,
            highlightthickness=0,
            bd=0,
            **kwargs
        )

        self.panel_color = panel_color
        self.border_color = border_color
        self.radius = radius
        self.border_width = border_width

        self.shape = self.create_polygon(
            0, 0, 0, 0,
            smooth=True,
            splinesteps=24,
            fill=self.panel_color,
            outline=self.border_color,
            width=self.border_width
        )

        self.inner = tk.Frame(self, bg=self.panel_color)
        self.window = self.create_window(
            12, 12,
            anchor="nw",
            window=self.inner
        )

        self.bind("<Configure>", self._resize_panel)

    def _rounded_points(self, width, height):
        r = min(self.radius, width / 2, height / 2)
        points = []

        corners = [
            (width - r, r, -90, 0),
            (width - r, height - r, 0, 90),
            (r, height - r, 90, 180),
            (r, r, 180, 270),
        ]

        for cx, cy, start, end in corners:
            for step in range(13):
                angle = (start + (end - start) * step / 12) * 3.14159265 / 180
                points.extend([
                    cx + r * __import__("math").cos(angle),
                    cy + r * __import__("math").sin(angle)
                ])

        return points

    def _resize_panel(self, event):
        width = max(event.width, 2)
        height = max(event.height, 2)

        self.coords(
            self.shape,
            *self._rounded_points(width - 2, height - 2)
        )

        self.coords(self.window, 12, 12)
        self.itemconfigure(
            self.window,
            width=max(1, width - 24),
            height=max(1, height - 24)
        )


class AERISDashboard:

    def __init__(self, root):

        self.root = root

        # Window Settings
        self.root.title("AERIS - Smart Vehicle Safety System")
        self.root.geometry("1200x800")
        self.root.minsize(1050, 700)
        self.root.configure(bg="#03110B")

        # Theme Colors
        self.bg = "#03110B"
        self.header_bg = "#061B12"
        self.card_bg = "#080D0B"
        self.panel_bg = "#050806"
        self.white = "#E8F5EC"
        self.muted = "#A9C5B2"
        self.accent = "#38F58A"

        # Individual graph colors
        self.mq135_color = "#168BFF"   # Blue
        self.mq7_color = "#A8FF3E"     # YEllow Green
        self.mq4_color = "#FF7300"     # Yellow

        # Graph Data
        self.max_points = 120
        self.graph_start_time = time.monotonic()

        self.time_data = deque(maxlen=self.max_points)
        self.mq135_data = deque(maxlen=self.max_points)
        self.mq7_data = deque(maxlen=self.max_points)
        self.mq4_data = deque(maxlen=self.max_points)

        self.graph_fills = []

        # Create GUI Sections
        self.create_header()
        self.create_sensor_cards()
        self.create_risk_status()
        self.create_graph_section()

        # Arduino Connection
        self.connection = ArduinoConnection("COM3", 9600)

        # Risk Classifier
        self.classifier = RiskClassifier()

        # Voice Assistant
        self.voice = VoiceAssistant()

        # Start Updates
        self.root.after(100, self.update_dashboard)

        # Close Event
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_dashboard
        )

    # ---------------------------------
    # HEADER
    # ---------------------------------

    
    def create_header(self):

        header = RoundedFrame(
            self.root,
            background=self.bg,
            panel_color=self.header_bg,
            border_color="#42F59B",
            radius=24,
            height=86
        )

        header.pack(
            fill="x",
            padx=32,
            pady=(22, 16)
        )

        # Title Container
        title_frame = tk.Frame(
            header.inner,
            bg=self.header_bg
        )

        title_frame.pack(expand=True, pady=15)

        # AERIS Text
        tk.Label(
            title_frame,
            text="Λ Ξ R I S",
            font=("Segoe UI", 31, "bold"),
            fg="#A8FF3E",
            bg=self.header_bg
        ).pack(side="left", padx=(0, 10))

        # Monitoring System Text
        tk.Label(
            title_frame,
            text="MONITORING SYSTEM",
            font=("Segoe UI", 25, "bold"),
            fg=self.white,
            bg=self.header_bg
        ).pack(side="left")


    # ---------------------------------
    # SENSOR CARDS
    # ---------------------------------

    def create_sensor_cards(self):

        cards_frame = tk.Frame(
            self.root,
            bg=self.bg
        )

        cards_frame.pack(
            fill="x",
            padx=22,
            pady=8
        )

        self.create_sensor_card(
            cards_frame,
            "≋",
            "MQ-135",
            "Air Quality",
            0,
            "#168BFF"
        )

        self.create_sensor_card(
            cards_frame,
            "CO",
            "MQ-7",
            "Carbon Monoxide",
            1,
            "#A8FF3E"
        )

        self.create_sensor_card(
            cards_frame,
            "♨",
            "MQ-4",
            "Methane",
            2,
            "#FF7300"
        )

        for i in range(3):
            cards_frame.grid_columnconfigure(i, weight=1)

    def create_sensor_card(
        self, parent, icon, name, description, column, border_color
    ):

        card = RoundedFrame(
            parent,
            background=self.bg,
            panel_color=self.card_bg,
            border_color=border_color,
            radius=26,
            height=175
        )

        card.grid(
            row=0,
            column=column,
            padx=9,
            sticky="nsew"
        )

        card.grid_propagate(False)
        card.inner.grid_columnconfigure(1, weight=1)

        # Sensor Icon
        tk.Label(
            card.inner,
            text=icon,
            font=("Arial", 34, "bold"),
            fg=border_color,
            bg=self.card_bg,
            width=3
        ).grid(
            row=0,
            column=0,
            rowspan=3,
            padx=(5, 8)
        )

        # Sensor Name
        tk.Label(
            card.inner,
            text=name,
            font=("Arial", 22, "bold"),
            fg=border_color,
            bg=self.card_bg
        ).grid(
            row=0,
            column=1,
            sticky="w",
            pady=(12, 0)
        )

        # Description
        tk.Label(
            card.inner,
            text=description,
            font=("Arial", 12),
            fg=self.muted,
            bg=self.card_bg
        ).grid(
            row=1,
            column=1,
            sticky="w"
        )

        # Reading
        value_label = tk.Label(
            card.inner,
            text="0",
            font=("Arial", 33, "bold"),
            fg=border_color,
            bg=self.card_bg
        )

        value_label.grid(
            row=2,
            column=1,
            sticky="w",
            pady=(3, 8)
        )

        # Save Labels
        if name == "MQ-135":
            self.mq135_value = value_label
        elif name == "MQ-7":
            self.mq7_value = value_label
        elif name == "MQ-4":
            self.mq4_value = value_label

    # ---------------------------------
    # RISK STATUS
    # ---------------------------------

    def create_risk_status(self):

        status_container = tk.Frame(
            self.root,
            bg=self.bg
        )

        status_container.pack(
            fill="x",
            pady=17
        )

        status_container.grid_columnconfigure(0, weight=1)
        status_container.grid_columnconfigure(2, weight=1)

        # Left Decorative Line
        tk.Frame(
            status_container,
            bg="#1E6845",
            height=3
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=22
        )

        # Rounded Status Panel
        self.status_panel = RoundedFrame(
            status_container,
            background=self.bg,
            panel_color="#030504",
            border_color="#38F56B",
            radius=22,
            width=300,
            height=135
        )

        self.status_panel.grid(row=0, column=1)
        self.status_panel.grid_propagate(False)

        tk.Label(
            self.status_panel.inner,
            text="SYSTEM RISK STATUS",
            font=("Arial", 17, "bold"),
            fg=self.white,
            bg="#030504"
        ).pack(pady=(9, 2))

        self.warmup_label = tk.Label(
            self.status_panel.inner,
            text="SENSOR WARMING UP",
            font=("Arial", 11, "bold"),
            fg="#FFD700",
            bg="#071D12"
        )

        self.warmup_label.pack()

        self.risk_label = tk.Label(
            self.status_panel.inner,
            text="WAITING FOR DATA",
            font=("Arial", 29, "bold"),
            fg="#00FF99",
            bg="#030504"
        )

        self.risk_label.pack()

        # Right Decorative Line
        tk.Frame(
            status_container,
            bg="#1E6845",
            height=3
        ).grid(
            row=0,
            column=2,
            sticky="ew",
            padx=22
        )

    # ---------------------------------
    # GRAPH SECTION
    # ---------------------------------

    def create_graph_section(self):

        self.graph_frame = tk.Frame(
            self.root,
            bg=self.bg
        )

        self.graph_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(3, 18)
        )

        self.figure = Figure(
            figsize=(11, 3),
            dpi=100,
            facecolor=self.bg
        )

        self.ax1 = self.figure.add_subplot(131)
        self.ax2 = self.figure.add_subplot(132)
        self.ax3 = self.figure.add_subplot(133)

        self.setup_graphs()

        self.figure.tight_layout(pad=2.0)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.graph_frame
        )

        self.canvas.draw()

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    def setup_graphs(self):

        graph_settings = [
            (self.ax1, "MQ-135", self.mq135_color),
            (self.ax2, "MQ-7", self.mq7_color),
            (self.ax3, "MQ-4", self.mq4_color)
        ]

        self.graph_lines = []
        self.graph_fills = [None, None, None]

        for index, (ax, title, color) in enumerate(graph_settings):

            ax.set_facecolor("#030504")

            ax.set_title(
                title,
                color=self.white,
                fontsize=15,
                fontweight="bold",
                pad=12
            )

            ax.set_xlabel(
                "Elapsed Time (MM.SS)",
                color=self.white,
                fontsize=10
            )

            ax.set_ylabel(
                "Sensor Reading",
                color=self.white,
                fontsize=10
            )

            ax.tick_params(
                colors="#D6E5DA",
                labelsize=9
            )

            ax.grid(
                True,
                color="#64736A",
                alpha=0.28,
                linewidth=0.8
            )

            for spine in ax.spines.values():
                spine.set_color("#3A5143")
                spine.set_linewidth(1.1)

            # Create each graph line once
            line, = ax.plot(
                [],
                [],
                color=color,
                linewidth=2.2
            )

            self.graph_lines.append(line)

            ax.set_xlim(0, 60)

            def format_time(x, pos):
                total_seconds = int(round(x))
                minutes, seconds = divmod(total_seconds, 60)
                return f"{minutes}.{seconds:02d}"

            ax.xaxis.set_major_formatter(FuncFormatter(format_time))

        self.figure.patch.set_facecolor(self.bg)

    def update_graphs(self):

        elapsed_time = list(self.time_data)

        sensor_data = [
            list(self.mq135_data),
            list(self.mq7_data),
            list(self.mq4_data)
        ]

        graph_axes = [
            self.ax1,
            self.ax2,
            self.ax3
        ]

        graph_colors = [
            self.mq135_color,
            self.mq7_color,
            self.mq4_color
        ]

        for index, (ax, line, data, color) in enumerate(
            zip(
                graph_axes,
                self.graph_lines,
                sensor_data,
                graph_colors
            )
        ):

            if not data:
                continue

            # Update existing line
            line.set_data(
                elapsed_time,
                data
            )

            # Remove previous shaded area
            if self.graph_fills[index] is not None:
                self.graph_fills[index].remove()
                self.graph_fills[index] = None

            # Calculate a readable dynamic Y-axis range
            data_min = min(data)
            data_max = max(data)
            data_range = data_max - data_min

            padding = max(data_range * 0.25, 5)
            lower_limit = data_min - padding
            upper_limit = data_max + padding

            ax.set_ylim(lower_limit, upper_limit)

            # Fill the area below the sensor line
            self.graph_fills[index] = ax.fill_between(
                elapsed_time,
                data,
                lower_limit,
                color=color,
                alpha=0.23,
                linewidth=0
            )

        # Keep latest 60 seconds visible
        if elapsed_time:

            current_time = elapsed_time[-1]

            left_limit = max(0, current_time - 60)
            right_limit = max(60, current_time)

            for ax in graph_axes:
                ax.set_xlim(left_limit, right_limit)

        self.canvas.draw_idle()

    # ---------------------------------
    # DASHBOARD UPDATES
    # ---------------------------------

    def update_dashboard(self):

        if not self.connection.connected:

            self.risk_label.config(
                text="CONNECTION LOST",
                fg="#FF3333"
            )

            self.root.after(
                500,
                self.update_dashboard
            )

            return

        sensor_data = self.connection.read_sensor_data()

        if self.connection.warming_up:
            self.warmup_label.pack()
        else:
            self.warmup_label.pack_forget()

        if sensor_data is not None:

            mq135, mq7, mq4 = sensor_data

            # Store Readings
            elapsed_time = time.monotonic() - self.graph_start_time

            self.time_data.append(elapsed_time)

            self.mq135_data.append(mq135)
            self.mq7_data.append(mq7)
            self.mq4_data.append(mq4)

            # Update Sensor Cards
            self.mq135_value.config(text=str(mq135))
            self.mq7_value.config(text=str(mq7))
            self.mq4_value.config(text=str(mq4))

            # Update Graphs
            self.update_graphs()

            # Risk Classification
            risk = self.classifier.classify_risk(
                mq135,
                mq7,
                mq4
            )

            # Send Status to Arduino
            self.connection.send_status(risk)

            # Voice Assistant
            self.voice.update_status(risk)

            # Risk Colors
            colors = {
                "SAFE": "#00FF99",
                "NORMAL": "#00BFFF",
                "SLIGHT_DANGER": "#FFD700",
                "DANGER": "#FF00F2A0",
                "EXTREME_DANGER": "#FF3333"
            }

            # Update Risk Status
            self.risk_label.config(
                text=risk.replace("_", " "),
                fg=colors[risk]
            )

        self.root.after(
            100,
            self.update_dashboard
        )

    # ---------------------------------
    # CLOSE DASHBOARD
    # ---------------------------------

    def close_dashboard(self):

        self.connection.close_connection()
        self.root.destroy()


# ---------------------------------
# MAIN
# ---------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = AERISDashboard(root)

    root.mainloop()
