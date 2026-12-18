"""Database helper. Change the password below to YOUR MySQL password."""
import mysql.connector

DB_CONFIG = {
    "host": "gateway01.ap-northeast-1.prod.aws.tidbcloud.com",
    "user": "2YptK6dK3Yoyvz5.root",
    "password": "kmwI9XLiHfIGDBbF",
    "database": "smart_healthcare",
}


def query(sql, params=(), one=False, commit=False):
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    if commit:
        conn.commit()
        result = cur.lastrowid
    else:
        result = cur.fetchone() if one else cur.fetchall()
    cur.close()
    conn.close()
    return result
