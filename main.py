# import random 
# from fastmcp import FastMCP

# mcp = FastMCP(name="demo server")

# @mcp.tool()
# def roll_dice(n_dice:int=1) -> list[int]:
#     return [random.randint(1,6)for _ in range(n_dice)]


# @mcp.tool()
# def add_numbers(a:float,b:float) -> float:
#     return a+b


# # def main():
# #     print("Hello from expense-tracker-mcp-server!")


# if __name__ == "__main__":
#     mcp.run()
    

from fastmcp import FastMCP
import os
from db import get_connection, init_db

CATEGORY_PATH = os.path.join(os.path.dirname(__file__), 'category.json')

mcp = FastMCP(name="expense-tracker")

init_db()

@mcp.tool()
def add_expense(date: str, amount: float, category: str, subcategory: str = "", note: str = ""):
    ''' Add a new expense to the database. '''
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO expenses (date,amount,category,subcategory,note) "
                "VALUES (%s,%s,%s,%s,%s) RETURNING id",
                (date, amount, category, subcategory, note)
            )
            new_id = cur.fetchone()["id"]
        conn.commit()
        return {"status": "ok", "id": new_id}
    finally:
        conn.close()

@mcp.tool()
def list_expenses(start_date: str, end_date: str):
    ''' List all the expenses in the database. '''
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id,date,amount,category,subcategory,note
                FROM expenses
                WHERE date BETWEEN %s AND %s
                ORDER BY date ASC
                """,
                (start_date, end_date)
            )
            return cur.fetchall()
    finally:
        conn.close()

@mcp.tool()
def summarize_expenses(start_date: str, end_date: str, category: str = None):
    ''' Summarize the expenses for a given period and category. '''
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                SELECT category, SUM(amount) as total_amount
                FROM expenses
                WHERE date BETWEEN %s AND %s
            """
            params = [start_date, end_date]
            if category:
                query += " AND category = %s"
                params.append(category)
            query += " GROUP BY category ORDER BY category ASC"
            cur.execute(query, params)
            return cur.fetchall()
    finally:
        conn.close()

@mcp.resource("expense://categories", mime_type='application/json')
def categories():
    with open(CATEGORY_PATH, 'r', encoding='utf-8') as f:
        return f.read()

@mcp.tool()
def delete_expense(id:int):
    ''' Delete an expense from the database. '''
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute('DELETE FROM expenses WHERE id = %s', (id,))
            deleted = cur.rowcount
        conn.commit()
        return {"status": "ok", "deleted": deleted}
    finally:
        conn.close()

@mcp.tool()
def update_expense(id:int, date:str, amount:float, category:str, subcategory:str="", note:str=""):
    ''' Update an expense in the database. date must be in YYYY-MM-DD format. '''
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                'UPDATE expenses SET date=%s, amount=%s, category=%s, '
                'subcategory=%s, note=%s WHERE id = %s',
                (date, amount, category, subcategory, note, id)
            )
            updated = cur.rowcount
        conn.commit()
        return {"status": "ok", "updated": updated}
    finally:
        conn.close()

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)