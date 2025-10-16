import sqlite3
import pathlib
import sys
import os

def main():
    schema_file = pathlib.Path("sql/schema.sql")
    db_file = pathlib.Path("poi.db")

    reset = "--reset" in sys.argv

    if reset and db_file.exists():
        os.remove(db_file)
        print("🗑️ 已刪除舊的 poi.db")

    if not schema_file.exists():
        print("⚠️ 找不到 sql/schema.sql，改由 ORM 自動建立")
        return

    with sqlite3.connect(db_file) as conn:
        sql = schema_file.read_text(encoding="utf-8")
        conn.executescript(sql)
        print("✅ schema ok，資料表已建立/更新到", db_file)

if __name__ == "__main__":
    main()
