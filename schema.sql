-- One row per reading received from the simulator (history is kept).
-- One compressor = gateway_id + slave_id.
CREATE TABLE IF NOT EXISTS readings (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    gateway_id  TEXT    NOT NULL,
    slave_id    TEXT    NOT NULL,
    run_state   INTEGER NOT NULL,   -- 0 = STOP, 1 = RUN
    air_p       REAL    NOT NULL,   -- pressure (bar)
    disc_t      REAL    NOT NULL,   -- temperature (deg C)
    motor_pow   INTEGER NOT NULL,   -- power (W); converted to kW only for display
    received_at TEXT    NOT NULL    -- server time when received, 'YYYY-MM-DD HH:MM:SS'
);

-- Makes "latest row per compressor" and future "last 30 minutes" queries fast.
CREATE INDEX IF NOT EXISTS idx_readings_compressor
    ON readings (gateway_id, slave_id, id);