import sqlite3, json
p=r"E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib"
con=sqlite3.connect("file:%s?mode=ro"%p.replace("\\","/"), uri=True)
cur=con.cursor()
cur.execute("select uuid,title,display_title,docType,length(dataStr),substr(dataStr,1,300) from components where uuid=?", ("c5606cc3eb36400ba3fb1fb208f596df",))
r=cur.fetchone()
print(r[:5])
print(repr(r[5])[:400])
# also find model of SIQ device: device row
cur.execute("select uuid,title,display_title,source from devices where title like '%SIQ%' or display_title like '%SIQ%'")
print(cur.fetchall()[:5])