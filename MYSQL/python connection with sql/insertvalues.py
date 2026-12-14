import mysql.connector
conn=mysql.connector.connect(host="localhost",user="root",password="2003",database="mydatabase")
mycursor=conn.cursor()
sql="insert into student (name,branch,id) values (%s,%s,%s)"
val=[("sachin","cse",1),("rahul","ece",2),("rohit","mech",3),("saurav","civil",4)]
mycursor.executemany(sql,val)
conn.commit()
print(mycursor.rowcount,"record inserted")