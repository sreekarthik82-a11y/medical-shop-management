from connection import get_connection
try:
    conn = get_connection()
    print("connected to MySQL Successfully!")
except Exception as e:
    print("Connection Failed:",e)