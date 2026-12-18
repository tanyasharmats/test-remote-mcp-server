from fastmcp import FastMCP
import os
import sqlite3
import tempfile

# The code folder is read-only on FastMCP Cloud, so keep the database somewhere writable:
# the DB_PATH environment variable if set, otherwise the system temp folder.
DB_PATH = os.environ.get("DB_PATH", os.path.join(tempfile.gettempdir(), "expenses.db"))
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")  # only read, so read-only is fine

mcp = FastMCP("ExpenseTracker")

def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL, amount REAL NOT NULL, category TEXT NOT NULL,
            subcategory TEXT DEFAULT '', note TEXT DEFAULT '')
        """)

init_db()        

@mcp.tool
def add_expense(date, amount, category, subcategory='', note=''):
    """add new expense entry to database"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("INSERT INTO expenses(date, amount, category, subcategory, note) VALUES(?,?,?,?,?)",
                        (date, amount, category, subcategory, note)
                        )
        return {'status': "ok", 'id': cur.lastrowid}


@mcp.tool
def list_expenses():
    """fetch all expenses from database"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT id, date, amount, category, subcategory, note FROM expenses ORDER BY id ASC")
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    # read fresh each time so you can edit the file without restarting
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return f.read()


# start the server
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)