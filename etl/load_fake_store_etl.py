import pandas as pd
import requests
import snowflake.connector
from datetime import datetime, timezone
import json
import OS

def run_etl():
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA")

    )
    cur = conn.cursor()

    def safe_value(v):
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return "NULL"
        elif isinstance(v, str):
            return "'" + v.replace("'", "''") + "'"
        elif isinstance(v, (int, float)):
            return str(v)
        elif isinstance(v, datetime):
            return "'" + v.strftime('%Y-%m-%d %H:%M:%S') + "'"
        elif isinstance(v, (dict, list)):
            json_str = json.dumps(v).replace("'", "''")
            return "'" + json_str + "'"
        else:
            return "'" + str(v).replace("'", "''") + "'"

    def merge_row_to_snowflake(cur, table_name, row, key_column='ID'):
        columns = row.index.tolist()
        key_column_upper = key_column.upper()
        col_str = ', '.join([c.upper() for c in columns])
        val_str = ', '.join([safe_value(row[c]) for c in columns])
        update_str = ', '.join([f'{c.upper()}={safe_value(row[c])}' for c in columns if c.upper() != key_column_upper])
        sql = f"""
        MERGE INTO {table_name} AS t
        USING (SELECT {val_str}) AS s ({col_str})
        ON t.{key_column_upper} = s.{key_column_upper}
        WHEN MATCHED THEN UPDATE SET {update_str}
        WHEN NOT MATCHED THEN INSERT ({col_str}) VALUES ({val_str});
        """
        cur.execute(sql)

    def load_products():
        url = "https://fakestoreapi.com/products"
        data = requests.get(url).json()
        df = pd.DataFrame(data)
        df['load_time'] = datetime.now(timezone.utc)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS PRODUCTS_STAGE (
            ID INT,
            TITLE STRING,
            PRICE FLOAT,
            DESCRIPTION STRING,
            CATEGORY STRING,
            IMAGE STRING,
            RATING STRING,
            LOAD_TIME TIMESTAMP
        )
        """)
        for _, row in df.iterrows():
            merge_row_to_snowflake(cur, 'PRODUCTS_STAGE', row, key_column='ID')

    def load_users():
        url = "https://fakestoreapi.com/users"
        data = requests.get(url).json()
        df = pd.DataFrame(data)
        df['load_time'] = datetime.now(timezone.utc)
        if '__v' in df.columns:
            df = df.drop(columns='__v')
        df['firstname'] = df['name'].apply(lambda x: x.get('firstname') if isinstance(x, dict) else None)
        df['lastname'] = df['name'].apply(lambda x: x.get('lastname') if isinstance(x, dict) else None)
        df = df.drop(columns='name')
        df['street'] = df['address'].apply(lambda x: x.get('street') if isinstance(x, dict) else None)
        df['city'] = df['address'].apply(lambda x: x.get('city') if isinstance(x, dict) else None)
        df['number'] = df['address'].apply(lambda x: x.get('number') if isinstance(x, dict) else None)
        df['zipcode'] = df['address'].apply(lambda x: x.get('zipcode') if isinstance(x, dict) else None)
        df = df.drop(columns='address')
        table_columns = [
            'id', 'email', 'username', 'password',
            'firstname', 'lastname',
            'street', 'city', 'number', 'zipcode',
            'phone', 'load_time'
        ]
        df = df[table_columns]
        cur.execute("""
        CREATE TABLE IF NOT EXISTS USERS_STAGE (
            ID INT,
            EMAIL STRING,
            USERNAME STRING,
            PASSWORD STRING,
            FIRSTNAME STRING,
            LASTNAME STRING,
            STREET STRING,
            CITY STRING,
            NUMBER INT,
            ZIPCODE STRING,
            PHONE STRING,
            LOAD_TIME TIMESTAMP
        )
        """)
        for _, row in df.iterrows():
            merge_row_to_snowflake(cur, 'USERS_STAGE', row, key_column='ID')

    def load_carts():
        url = "https://fakestoreapi.com/carts"
        data = requests.get(url).json()
        df = pd.DataFrame(data)
        df['load_time'] = datetime.now(timezone.utc)
        if '__v' in df.columns:
            df = df.drop(columns='__v')
        df['productId'] = df['products'].apply(lambda x: x.get('productId') if isinstance(x, dict) else None)
        df['quantity'] = df['products'].apply(lambda x: x.get('quantity') if isinstance(x, dict) else None)
        table_columns = ['id', 'userId', 'date', 'productId', 'quantity', 'load_time']
        df = df[table_columns]
        cur.execute("""
        CREATE TABLE IF NOT EXISTS CARTS_STAGE (
            ID INT,
            USERID INT,
            DATE STRING,
            PRODUCTID STRING,
            QUANTITY INT,
            LOAD_TIME TIMESTAMP
        )
        """)
        for _, row in df.iterrows():
            merge_row_to_snowflake(cur, 'CARTS_STAGE', row, key_column='ID')

    load_products()
    load_users()
    load_carts()
    conn.commit()
    cur.close()
    conn.close()