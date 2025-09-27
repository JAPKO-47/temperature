import tkinter as tk
from tkinter import ttk
import time
import threading
import platform
import subprocess
import psutil
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class CpuTempMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("CPU Temperature Monitor")
        self.root.geometry("600x400")

        self.label = ttk.Label(root, text="CPU Temperature: -- °C", font=("Arial", 14))
        self.label.pack(pady=10)

        self.fig, self.ax = plt.subplots(figsize=(5, 3))
        self.ax.set_title("CPU Temperature Over Time")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temp (°C)")
        self.line, = self.ax.plot([], [], color="red")

        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.times = []
        self.temps = []
        self.start_time = time.time()

        self.system = platform.system()

        self.running = True
        threading.Thread(target=self.update_temp, daemon=True).start()

    def get_cpu_temp(self):
        try:
            if self.system == "Linux":
                temps = psutil.sensors_temperatures()
                if temps:
                    for name, entries in temps.items():
                        for entry in entries:
                            if "core" in entry.label.lower() or "cpu" in name.lower():
                                return entry.current
                    return list(temps.values())[0][0].current
                return None

            elif self.system == "Windows":
                import wmi
                w = wmi.WMI(namespace="root\OpenHardwareMonitor")
                temperature_infos = w.Sensor()
                for sensor in temperature_infos:
                    if sensor.SensorType == u'Temperature' and "CPU" in sensor.Name:
                        return float(sensor.Value)
                return None

            elif self.system == "Darwin":
                output = subprocess.check_output(["osx-cpu-temp"]).decode().strip()
                return float(output.replace("°C", ""))

            else:
                return None

        except Exception:
            return None

    def update_temp(self):
        while self.running:
            temp = self.get_cpu_temp()
            elapsed = time.time() - self.start_time

            if temp is not None:
                self.label.config(text=f"CPU Temperature: {temp:.1f} °C")
                self.times.append(elapsed)
                self.temps.append(temp)

                if len(self.times) > 60:
                    self.times = self.times[-60:]
                    self.temps = self.temps[-60:]

                self.line.set_data(self.times, self.temps)
                self.ax.relim()
                self.ax.autoscale_view()
                self.canvas.draw()
            else:
                self.label.config(text="Could not read CPU temperature.")

            time.sleep(2)

    def on_close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CpuTempMonitor(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
