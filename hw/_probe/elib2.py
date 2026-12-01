import sqlite3
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
for t in ("components","devices","documents","resources"):
    try:
        cur.execute("PRAGMA table_info(%s)"%t)
        cols=[r[1] for r in cur.fetchall()]
        cur.execute("select count(*) from %s"%t); n=cur.fetchone()[0]
        print("==",t,n,cols[:20])
    except Exception as e:
        print(t,"ERR",e)