import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "immobilien.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS objekte (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dateiname TEXT,
            erstellt_am TEXT NOT NULL,
            inputs_json TEXT NOT NULL,
            ergebnisse_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_objekt(name: str, dateiname: str, inputs: dict, ergebnisse: dict) -> int:
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO objekte (name, dateiname, erstellt_am, inputs_json, ergebnisse_json)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            name,
            dateiname,
            datetime.now().isoformat(timespec="seconds"),
            json.dumps(inputs, ensure_ascii=False),
            json.dumps(ergebnisse, ensure_ascii=False),
        ),
    )
    conn.commit()
    objekt_id = cur.lastrowid
    conn.close()
    return objekt_id


def list_objekte():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, name, dateiname, erstellt_am, inputs_json, ergebnisse_json "
        "FROM objekte ORDER BY id DESC"
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        result.append({
            "id": row["id"],
            "name": row["name"],
            "dateiname": row["dateiname"],
            "erstellt_am": row["erstellt_am"],
            "inputs": json.loads(row["inputs_json"]),
            "ergebnisse": json.loads(row["ergebnisse_json"]),
        })
    return result


def get_objekt(objekt_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, name, dateiname, erstellt_am, inputs_json, ergebnisse_json "
        "FROM objekte WHERE id = ?",
        (objekt_id,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "dateiname": row["dateiname"],
        "erstellt_am": row["erstellt_am"],
        "inputs": json.loads(row["inputs_json"]),
        "ergebnisse": json.loads(row["ergebnisse_json"]),
    }


def delete_objekt(objekt_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM objekte WHERE id = ?", (objekt_id,))
    conn.commit()
    conn.close()
