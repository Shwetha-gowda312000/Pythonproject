import mysql.connector

conn=mysql.connector.connect(
    host="localhost",
    user="root",
    password="Nttdata@123",
    database="TrainingInstitute",
    auth_plugin='mysql_native_password'
    )
mycursor=conn.cursor()
mycursor.execute("SHOW DATABASES")
   # print("Connection established")


for db in mycursor:
    print(db)
    
