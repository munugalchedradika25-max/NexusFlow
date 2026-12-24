
from flask import Flask, render_template, request, redirect, url_for
from database import get_connection, initialize_database
import random

app = Flask(__name__)

initialize_database()


@app.route("/")
def home():

    temperature = round(random.uniform(25, 35), 1)
    humidity = round(random.uniform(50, 80), 1)

    conn = get_connection()
    cursor = conn.cursor()

    # Save sensor data
    cursor.execute("""
        INSERT INTO sensor_data
        (temperature, humidity, device_status)
        VALUES (?, ?, ?)
    """, (temperature, humidity, "Online"))

    # Automatic Rules Engine
    cursor.execute("""
        SELECT rule_name, threshold
        FROM rules
        WHERE status = 'Active'
    """)

    active_rules = cursor.fetchall()

    for rule in active_rules:
        if temperature > rule["threshold"]:
            message = (
                f"ALERT: {rule['rule_name']}! "
                f"Temperature is {temperature}°C. "
                f"Threshold is {rule['threshold']}°C."
            )

            cursor.execute("""
                INSERT INTO alerts (message)
                VALUES (?)
            """, (message,))

    # Device counts
    cursor.execute("SELECT COUNT(*) FROM devices")
    total_devices = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM devices
        WHERE device_status = 'Online'
    """)
    online_devices = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM devices
        WHERE device_status = 'Offline'
    """)
    offline_devices = cursor.fetchone()[0]

    # Recent readings
    cursor.execute("""
        SELECT temperature, humidity, created_at
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 10
    """)

    readings = cursor.fetchall()

    conn.commit()
    conn.close()

    readings = list(reversed(readings))

    return render_template(
        "index.html",
        temperature=temperature,
        humidity=humidity,
        total_devices=total_devices,
        online_devices=online_devices,
        offline_devices=offline_devices,
        readings=readings
    )


@app.route("/devices", methods=["GET", "POST"])
def devices():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        device_name = request.form.get("device_name")
        device_status = request.form.get("device_status")

        if device_name:
            cursor.execute("""
                INSERT INTO devices (device_name, device_status)
                VALUES (?, ?)
            """, (device_name, device_status))
            conn.commit()

        conn.close()
        return redirect(url_for("devices"))

    cursor.execute("SELECT * FROM devices ORDER BY id DESC")
    devices_list = cursor.fetchall()
    conn.close()

    return render_template("devices.html", devices=devices_list)


@app.route("/rules", methods=["GET", "POST"])
def rules():

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        rule_name = request.form.get("rule_name")
        threshold = request.form.get("threshold")

        if rule_name and threshold:
            cursor.execute("""
                INSERT INTO rules (rule_name, threshold, status)
                VALUES (?, ?, 'Active')
            """, (rule_name, float(threshold)))
            conn.commit()

        conn.close()
        return redirect(url_for("rules"))

    cursor.execute("SELECT * FROM rules ORDER BY id DESC")
    rules_list = cursor.fetchall()
    conn.close()

    return render_template("rules.html", rules=rules_list)


@app.route("/alerts")
def alerts():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM alerts
        ORDER BY id DESC
    """)

    alerts_list = cursor.fetchall()
    conn.close()

    return render_template("alerts.html", alerts=alerts_list)


if __name__ == "__main__":
    app.run(debug=True)
