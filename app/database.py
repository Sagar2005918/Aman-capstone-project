import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import IntegrityError

def connect():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "eventhub"), user=os.getenv("DB_USER", "eventhub"),
        password=os.getenv("DB_PASSWORD", "eventhub-local"), connect_timeout=3
    )

def initialize_database():
    for attempt in range(12):
        try:
            with connect() as conn, conn.cursor() as cur:
                cur.execute("CREATE TABLE IF NOT EXISTS events (id SERIAL PRIMARY KEY, title VARCHAR(120) NOT NULL, description TEXT NOT NULL, venue VARCHAR(120) NOT NULL, event_date DATE NOT NULL, capacity INTEGER NOT NULL CHECK (capacity > 0))")
                cur.execute("CREATE TABLE IF NOT EXISTS registrations (id SERIAL PRIMARY KEY, event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE, name VARCHAR(80) NOT NULL, email VARCHAR(160) NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), UNIQUE(event_id, email))")
                cur.execute("INSERT INTO events(title,description,venue,event_date,capacity) SELECT 'DevOps Demo Day','A student showcase for cloud and automation projects.','Auditorium A',CURRENT_DATE + 7,80 WHERE NOT EXISTS (SELECT 1 FROM events)")
            return
        except psycopg2.OperationalError:
            if attempt == 11: raise
            time.sleep(2)

def list_events(limit=None):
    sql = "SELECT e.id,e.title,e.description,e.venue,to_char(e.event_date, 'YYYY-MM-DD') AS event_date,e.capacity,COUNT(r.id)::int AS registered FROM events e LEFT JOIN registrations r ON r.event_id=e.id GROUP BY e.id ORDER BY e.event_date,e.id"
    if limit is not None: sql += " LIMIT %s"
    with connect() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql, (limit,) if limit is not None else None)
        return [dict(row) for row in cur.fetchall()]

def register_attendee(event_id, name, email):
    try:
        with connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT capacity FROM events WHERE id=%s FOR UPDATE", (event_id,))
            row=cur.fetchone()
            if not row: raise ValueError("Event not found.")
            cur.execute("SELECT COUNT(*) FROM registrations WHERE event_id=%s", (event_id,))
            if cur.fetchone()[0] >= row[0]: raise ValueError("This event is full.")
            cur.execute("INSERT INTO registrations(event_id,name,email) VALUES (%s,%s,%s)", (event_id,name,email))
    except IntegrityError as exc:
        raise ValueError("This email is already registered for the event.") from exc
