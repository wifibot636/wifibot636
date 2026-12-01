import sqlite3
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
cur.execute("select docType,count(*) from components group by docType")
print(cur.fetchall())
cur.execute("select uuid,title,display_title,docType,length(dataStr) from components where docType like '%MODEL%' or docType like '%D3%' limit 10")
for r in cur.fetchall(): print(r)
cur.execute("select count(*) from components where uuid like 'c5606cc3%'")
print("byprefix", cur.fetchone())