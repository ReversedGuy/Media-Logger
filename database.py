import sqlite3

DB_NAME = "movies.db"

# a small helper to connect to the DB without repeating code.
def connect_db():
    conn = sqlite3.connect(DB_NAME)
    return conn

# create Database table
def create_tables():
    with connect_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                imdb_id TEXT UNIQUE,
                title TEXT,
                year TEXT,
                media_type TEXT,
                genre TEXT,
                rating TEXT,
                plot TEXT,
                poster_url TEXT,
                status TEXT,
                favorite INTEGER DEFAULT 0
            )
        """)
        conn.commit
    

# add a movie to the DB, or update its status if imdb_id exists
def insert_movie(data, status="watchlist"):
    with connect_db() as conn:
        cursor = conn.cursor()

        # Check if movie already exists
        cursor.execute("SELECT id FROM media WHERE imdb_id = ?", (data.get("imdbID"),))
        existing = cursor.fetchone()

        if existing:
            # Just update status
            cursor.execute("UPDATE media SET status = ? WHERE imdb_id = ?", (status, data.get("imdbID")))
        else:
            # Insert fresh
            cursor.execute("""
                INSERT INTO media (imdb_id, title, year, media_type, genre, rating, plot, poster_url, status, favorite)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """, (
                data.get("imdbID", ""),
                data.get("Title", ""),
                data.get("Year", ""),
                data.get("Type", ""),
                data.get("Genre", ""),
                data.get("imdbRating", ""),
                data.get("Plot", ""),
                data.get("Poster", ""),
                status
            ))
        conn.commit()

# marks/unmarks a movie as favorite (0: unfavorite, 1: favorite)
def update_favorite(title, value):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("UPDATE media SET favorite = ? WHERE title = ?", (value, title))
    conn.commit()
    conn.close()

# mark as watched/move from watchlist to watched
def move_to_watched(title):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("UPDATE media SET status = 'watched' WHERE title = ?", (title,))
    conn.commit()
    conn.close()

# only removes movie from watchlist
def delete_from_watchlist(title):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM media WHERE title = ? AND status = 'watchlist'", (title,))
    conn.commit()
    conn.close()

# get all movies in a particular tab, ie. Watched, Watchlist and Favorites
def get_movies_by_status(status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM media WHERE status = ?", (status,))
    rows = cur.fetchall()
    conn.close()
    return rows

# get all movies which are favorited 
def get_favorites():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM media WHERE favorite = 1")
    rows = cur.fetchall()
    conn.close()
    return rows

# remove a movie from watchlist/watched
def delete_by_title_and_status(title, status):
    with connect_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM media WHERE title = ? AND status = ?", (title, status))
        conn.commit()
