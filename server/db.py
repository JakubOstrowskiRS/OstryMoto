import sqlite3
from pathlib import Path

SEED_RIDES = [
    ("tor", "Tor", 44, "img/08-cbr-bok.jpg"),
    ("tor", "Tor", 36, "img/07-tor-zakret.jpg"),
    ("tor", "Tor", 41, "img/13-luk.jpg"),
    ("ekipa", "Ekipa", 58, "img/09-dwoch-na-torze.jpg"),
    ("garaz", "Garaż", 15, "img/11-warsztat.jpg"),
    ("garaz", "Garaż", 9, "img/14-garaz-rama.jpg"),
]


def connect(database_path):
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path):
    with connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS rides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cat TEXT NOT NULL,
                tag TEXT NOT NULL,
                km INTEGER NOT NULL,
                image TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL
            );
            """
        )
        count = connection.execute("SELECT COUNT(*) FROM rides").fetchone()[0]
        if count == 0:
            connection.executemany(
                "INSERT INTO rides (cat, tag, km, image) VALUES (?, ?, ?, ?)",
                SEED_RIDES,
            )
        connection.commit()


def ride_to_dict(row):
    return {
        "id": row["id"],
        "cat": row["cat"],
        "tag": row["tag"],
        "km": row["km"],
        "image": row["image"],
    }


SORTS = {
    "id": "id ASC",
    "km": "km DESC, id ASC",
    "cat": "cat ASC, id ASC",
}


def list_rides(database_path, cat=None, sort="id"):
    query = "SELECT id, cat, tag, km, image FROM rides"
    params = []
    if cat:
        query += " WHERE cat = ?"
        params.append(cat)
    query += " ORDER BY " + SORTS.get(sort, SORTS["id"])
    with connect(database_path) as connection:
        rows = connection.execute(query, params).fetchall()
    return [ride_to_dict(row) for row in rows]


def get_ride(database_path, ride_id):
    with connect(database_path) as connection:
        row = connection.execute(
            "SELECT id, cat, tag, km, image FROM rides WHERE id = ?",
            (ride_id,),
        ).fetchone()
    return ride_to_dict(row) if row else None


def create_ride(database_path, ride):
    with connect(database_path) as connection:
        cursor = connection.execute(
            "INSERT INTO rides (cat, tag, km, image) VALUES (?, ?, ?, ?)",
            (ride["cat"], ride["tag"], ride["km"], ride["image"]),
        )
        connection.commit()
        ride_id = cursor.lastrowid
    return get_ride(database_path, ride_id)


def update_ride(database_path, ride_id, ride):
    with connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE rides SET cat = ?, tag = ?, km = ?, image = ? WHERE id = ?",
            (ride["cat"], ride["tag"], ride["km"], ride["image"], ride_id),
        )
        connection.commit()
        if cursor.rowcount == 0:
            return None
    return get_ride(database_path, ride_id)


def delete_ride(database_path, ride_id):
    with connect(database_path) as connection:
        cursor = connection.execute("DELETE FROM rides WHERE id = ?", (ride_id,))
        connection.commit()
        return cursor.rowcount > 0


def ride_stats(database_path):
    with connect(database_path) as connection:
        totals = connection.execute(
            "SELECT COUNT(*) AS rides, COALESCE(SUM(km), 0) AS km FROM rides"
        ).fetchone()
        rows = connection.execute(
            "SELECT cat, tag, COUNT(*) AS rides, COALESCE(SUM(km), 0) AS km FROM rides GROUP BY cat, tag ORDER BY cat"
        ).fetchall()
    return {
        "rides": totals["rides"],
        "km": totals["km"],
        "categories": [
            {"cat": row["cat"], "tag": row["tag"], "rides": row["rides"], "km": row["km"]}
            for row in rows
        ],
    }


def list_messages(database_path):
    with connect(database_path) as connection:
        rows = connection.execute(
            "SELECT id, name, email, message FROM messages ORDER BY id DESC"
        ).fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "message": row["message"],
        }
        for row in rows
    ]


def create_message(database_path, message):
    with connect(database_path) as connection:
        cursor = connection.execute(
            "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
            (message["name"], message["email"], message["message"]),
        )
        connection.commit()
        return cursor.lastrowid
