import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root@123",
    database="civicconnect"
)

print("Database Connected Successfully")