import re
import nzpy

try:
    conn = nzpy.connect(user="HOSAM", password="Passw0rd@12", host="10.0.30.30", port=31969, database="MARS")
    cur = conn.cursor()
except:
    pass

def check_sql_safety(sql_query):
    match = re.search(re.compile(r"\b(ABORT|ALTER|ANALYZE|BEGIN|CALL|CHECKPOINT|CLUSTER|COMMIT|CONNECT|COPY|CREATE|DELETE|DISCARD|DISCONNECT|DO|DROP|ENABLE|EXEC|EXECUTE|EXPORT|GRANT|GROOM|IMPORT|INSERT|LOAD|LOCK|MERGE|OPTIMIZE|PERFORM|REINDEX|REFRESH|RENAME|REPAIR|RESET|REVOKE|ROLLBACK|RUNSTATS|SAVEPOINT|SET|START|STOP|SUSPEND|RESUME|TRUNCATE|UNLOAD|UNLOCK|UNSET|UPDATE|VACUUM|GENERATE|CHECK)\b", re.IGNORECASE), sql_query)
    if match:
        return
    else:
        return sql_query


def clean_sql(sql_query):
    sql_query = re.search(r"```sql(.*?)```", sql_query, re.DOTALL).group(1).strip()
    sql_query = re.sub(
        r'\bDM_CUSTOMER_DETAIL\b', 'mars.master.DM_CUSTOMER_DETAIL',
        re.sub(r'\bTARGET_SEGMENTATION\b', 'TAREGT_SEGMENTAION',
                re.sub(r'\bTARGET_SEGMENTAION\b', 'TAREGT_SEGMENTAION', sql_query))
    )
    return sql_query


def execute_sql(sql_query):
    sql_query = check_sql_safety(sql_query)
    if not sql_query:
        return sql_query
    
    sql_query = clean_sql(sql_query)

    try:
        cur.execute(sql_query)
        rows = cur.fetchall()
        return {"success": True, "results": rows, "sql_query":sql_query}
    except:
        return {"success": False, "results": None, "sql_query":sql_query}


def exit_connection():
    try:
        cur.close()
        conn.close()
    except:
        pass