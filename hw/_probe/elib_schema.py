import sqlite3
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
cur.execute("select name,type from sqlite_master where type in ('table','view')")
rows=cur.fetchall()
print(len(rows))
for n,t in rows[:60]: print(t,n)