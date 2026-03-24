from db_connection import get_snowflake_connection

conn = get_snowflake_connection()

cursor = conn.cursor()
cursor.execute("SELECT CURRENT_VERSION()")

print("Snowflake Connected:", cursor.fetchone())

cursor.close()
conn.close()