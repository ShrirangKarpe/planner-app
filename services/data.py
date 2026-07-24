from datetime import date
from services.supabase_client import get_client

WEDDING_DATE = date(2027, 2, 15)
WEDDING_NAME = "Our Maharashtrian Wedding"

def wedding_date():
    return WEDDING_DATE

def wedding_name():
    return WEDDING_NAME

def list_rows(table, wedding_id, limit=500):
    client = get_client()
    return client.table(table).select("*").eq("wedding_id", wedding_id).order("created_at", desc=True).limit(limit).execute().data or []

def count_rows(table, wedding_id):
    client = get_client()
    result = client.table(table).select("id", count="exact").eq("wedding_id", wedding_id).execute()
    return result.count or 0

def insert_row(table, data):
    return get_client().table(table).insert(data).execute()

def update_row(table, row_id, data):
    return get_client().table(table).update(data).eq("id", row_id).execute()

def delete_row(table, row_id):
    return get_client().table(table).delete().eq("id", row_id).execute()
