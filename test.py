import fastmcp from FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.dirname(__file__),'expense.db')

mcp = FastMCP(name="expense-tracker")

# initializing database

def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT DEFAULT '',
            note TEXT DEFAULT ''
        )
        """)

init_db()

@mcp.tool()
def add_expense(date,amount,category,subcategory="",note=""):
    ''' Add a new expense to the database. '''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            "INSERT INTO expenses (date,amount,category,subcategory,note) VALUES (?,?,?,?,?)",(date,amount,category,subcategory,note)
        )
        return {"status":"ok","id":cur.lastrowid}

@mcp.tool()
def list_expenses(start_date,end_date):
    ''' List all the expenses in the database. '''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            SELECT id,date,amount,category,subcategory,note 
            FROM expenses 
            WHERE date between ? and ? 
            ORDER BY date ASC
            """,
            (start_date,end_date)
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

@mcp.tool()
def summarize_expenses(start_date,end_date,category=None):
    ''' Summarize the expenses for a given period and category. '''
    with sqlite3.connect(DB_PATH) as c:
        query = (
            """ 
            SELECT category, SUM(amount) as total_amount
            FROM expenses
            WHERE date between ? and ?
            """
        )

        params = [start_date,end_date,category]
        if category:
            query += " AND category = ?"
            params.append(category)
    
        query += " GROUP BY category ORDER BY category ASC" 

        cur = c.execute(query,params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

    return [dict(zip(cols,r))for r in cur.fetchall()]

@mcp.tool()
def delete_expense(id):
    ''' Delete an expense from the database. '''
    with sqlite3.connect(DB_PATH) as c:
        del = c.execute('DELETE FROM expenses WHERE id = ?',(id))
        return {"status":"ok","deleted":del.rowcount}

@mcp.tool()
def update_expense(id,date,amount,category,subcategory="",note=""):
    ''' Update an expense in the database. '''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute('UPDATE expenses SET date = ?, amount = ?, category = ?, subcategory = ?, note = ? WHERE id = ?',(date,amount,category,subcategory,note,id))
        return {"status":"ok","updated":cur.rowcount}

if __name__ == "__main__":
    mcp.run()