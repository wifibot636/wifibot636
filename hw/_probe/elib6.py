import sqlite3
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
for pat in ("%SIQ%","%c5606cc3%"):
    cur.execute("select uuid,title,display_title,docType,length(dataStr) from components where title like ? or display_title like ? or uuid like ?", (pat,pat,pat))
    print(pat, cur.fetchall()[:10])
# what are docType 32 rows
cur.execute("select uuid,title,display_title,docType from components where docType=32 limit 10")
print("dt32", cur.fetchall())
cur.execute("select uuid,title,display_title,docType from components where docType=29 limit 5")
print("dt29", cur.fetchall())