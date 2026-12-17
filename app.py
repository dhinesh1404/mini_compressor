import os
import sqlite3
from datetime import datetime

from flask import Flask, jsonify, render_template_string, request

# ---------- Settings ----------
HERE = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(HERE, "compressor.db")
SCHEMA_FILE = os.path.join(HERE, "schema.sql")
HOT_LIMIT = 100  # temperature (deg C) at or above this shows red

app = Flask(__name__)


# ---------- Database helpers ----------
def open_db():
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row  # lets us write row["disc_t"]
    return db


def create_table():
    db = open_db()
    with open(SCHEMA_FILE, encoding="utf-8") as f:
        db.executescript(f.read())
    db.close()


# ---------- Door 1: receive and save ----------
@app.post("/collect")
def collect():
    msg = request.get_json(silent=True)

    try:
        gateway_id = str(msg["gateway_id"])
        slave_id = str(msg["slave_id"])

        # "data" is a list of {"name": ..., "value": ...}.
        # Turn it into a lookup: values["DISC_T"] -> 83.4
        values = {}
        for item in msg["data"]:
            values[item["name"]] = item["value"]

        run_state = int(values["RUN_STATE"])
        air_p = float(values["AIR_P"])
        disc_t = float(values["DISC_T"])
        motor_pow = int(values["MOTOR_POW"])
    except (TypeError, KeyError, ValueError):
        return jsonify(result=False), 400  # bad data

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    db = open_db()
    db.execute(
        "INSERT INTO readings (gateway_id, slave_id, run_state, air_p, disc_t,"
        " motor_pow, received_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (gateway_id, slave_id, run_state, air_p, disc_t, motor_pow, now),
    )
    db.commit()
    db.close()

    return jsonify(result=True)


# ---------- Door 2: show the status page ----------
# Newest row of each compressor (gateway_id + slave_id).
LATEST_SQL = """
SELECT r.*
FROM readings r
JOIN (SELECT MAX(id) AS max_id FROM readings GROUP BY gateway_id, slave_id) m
  ON r.id = m.max_id
ORDER BY r.gateway_id, r.slave_id
"""

PAGE = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="10">  <!-- reload every 10 seconds -->
<title>Compressor status</title>
<style>
  body { font-family: sans-serif; margin: 2rem; }
  table { border-collapse: collapse; width: 100%; }
  th, td { padding: .6rem; text-align: left; border-bottom: 1px solid #ccc; }
  th { background: #f0f0f0; }
  tr.run  td { background: #dff3e4; }              /* green */
  tr.stop td { background: #e8e8e8; color: #666; } /* gray  */
  tr.hot  td { background: #f8d0d0; color: #8a1111; font-weight: bold; } /* red */
</style>
</head>
<body>
<h1>Compressor status</h1>
{% if rows %}
<table>
  <tr><th>Gateway</th><th>No.</th><th>Status</th><th>Pressure</th>
      <th>Temp.</th><th>Power</th><th>Last received</th></tr>
  {% for r in rows %}
  <tr class="{{ r.color }}">
    <td>{{ r.gateway_id }}</td>
    <td>{{ r.slave_id }}</td>
    <td>{{ r.status }}</td>
    <td>{{ "%.2f"|format(r.air_p) }} bar</td>
    <td>{{ "%.1f"|format(r.disc_t) }} &deg;C</td>
    <td>{{ "%.1f"|format(r.kw) }} kW</td>
    <td>{{ r.time }}</td>
  </tr>
  {% endfor %}
</table>
{% else %}
<p>No data yet. Start the simulator.</p>
{% endif %}
</body>
</html>"""


@app.get("/")
def home():
    db = open_db()
    latest = db.execute(LATEST_SQL).fetchall()
    db.close()

    rows = []
    for r in latest:
        running = r["run_state"] == 1
        hot = r["disc_t"] >= HOT_LIMIT

        # Color rule: red is checked first, so red wins.
        if hot:
            color = "hot"
        elif running:
            color = "run"
        else:
            color = "stop"

        status = "RUN" if running else "STOP"
        if hot:
            status = status + " (HIGH TEMP)"

        rows.append({
            "gateway_id": r["gateway_id"],
            "slave_id": r["slave_id"],
            "status": status,
            "color": color,
            "air_p": r["air_p"],
            "disc_t": r["disc_t"],
            "kw": (r["motor_pow"] + 50) // 100 / 10,  # watts -> kW, 1 decimal
            "time": r["received_at"][11:],            # keep HH:MM:SS
        })

    return render_template_string(PAGE, rows=rows)


# ---------- Start ----------
if __name__ == "__main__":
    create_table()
    app.run(host="127.0.0.1", port=5000)