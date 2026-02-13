from flask import Flask, render_template_string
from prometheus_client import start_http_server, Counter
import threading
import wmi
import time

app = Flask(__name__)

# Prometheus Metrics: Pendrive detect hone par count badhega
USB_DETECTIONS = Counter('usb_detections_total', 'Total number of USB devices detected')

# Global list alerts store karne ke liye
alerts = []

def monitor_usb_logic():
    """Background task jo pendrive detect karega"""
    c = wmi.WMI()
    # Windows notification watch karega jab naya disk insert ho
    watcher = c.watch_for(
        notification_type="Creation",
        wmi_class="Win32_LogicalDisk",
        delay_secs=2
    )
    
    while True:
        try:
            drive = watcher()
            if drive.DriveType == 2:  # DriveType 2 = Removable Disk
                msg = f"ALERT: Pendrive {drive.DeviceID} detected at {time.strftime('%H:%M:%S')}"
                print(msg)
                alerts.append(msg)
                USB_DETECTIONS.inc() # Prometheus metric update
        except:
            pass

@app.route('/')
def home():
    # Dashboard par alerts dikhane ke liye simple HTML
    html_template = """
    <html>
        <head><title>DevOps Security</title></head>
        <body style="font-family: Arial; padding: 20px;">
            <h1>Autonomous DevOps Security System Running</h1>
            <hr>
            <h3>Live Security Alerts (USB/Software):</h3>
            <ul>
                {% for alert in alerts %}
                    <li style="color: red;"><b>{{ alert }}</b></li>
                {% else %}
                    <li>No threats detected. System secure.</li>
                {% endfor %}
            </ul>
            <p><small>Prometheus metrics available on port 8000</small></p>
        </body>
    </html>
    """
    return render_template_string(html_template, alerts=alerts[-10:]) # Sirf last 10 alerts dikhayega

if __name__ == "__main__":
    # 1. Start Prometheus server
    start_http_server(8000)
    
    # 2. Start USB Monitor in Background Thread
    monitor_thread = threading.Thread(target=monitor_usb_logic, daemon=True)
    monitor_thread.start()
    
    # 3. Start Flask App
    print("Security System Started on http://192.168.52.34:5000")
    app.run(host='0.0.0.0', port=5000)
