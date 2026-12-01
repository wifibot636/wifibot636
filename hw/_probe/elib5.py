import sqlite3
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
cur.execute("PRAGMA table_info(attributes)")
print([r[1] for r in cur.fetchall()])
cur.execute("select count(*) from attributes"); print("rows",cur.fetchone()[0])
cur.execute("select * from attributes limit 3")
for r in cur.fetchall(): print(str(r)[:400])
cur.execute("select count(*) from attributes where uuid like 'c5606cc3%' or parent_uuid like 'c5606cc3%'")
print("uuidhits",cur.fetchone())