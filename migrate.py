import sqlite3

def update_db():
    try:
        conn = sqlite3.connect("mma_database.db")
        cursor = conn.cursor()
        # ვამატებთ rank სვეტს
        cursor.execute("ALTER TABLE fighters ADD COLUMN rank INTEGER")
        conn.commit()
        print("წარმატებით დაემატა 'rank' სვეტი! ახლა შეგიძლია გაუშვა შენი მთავარი პროგრამა.")
    except sqlite3.OperationalError:
        print("სვეტი 'rank' უკვე არსებობს, ყველაფერი რიგზეა.")
    finally:
        conn.close()

update_db()