import sqlite3

def main():
    conn = sqlite3.connect("poi.db")
    c = conn.cursor()

    print("📋 columns in poi_embedding:")
    for row in c.execute("PRAGMA table_info(poi_embedding)"):
        print(row)  # (cid, name, type, notnull, dflt_value, pk)

    conn.close()

if __name__ == "__main__":
    main()
