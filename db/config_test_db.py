import psycopg2
from psycopg2 import Error

connection = False

try:
    connection = psycopg2.connect(user="xnwhzlfi", password="QVfuen46r7LD2TNJEKG8ZiNOVkpzQRxa", host="hattie.db.elephantsql.com", database="xnwhzlfi")

    cursor = connection.cursor()

    create_table_query = """
    CREATE TABLE ad
    (ID          INT     PRIMARY KEY     GENERATED ALWAYS AS IDENTITY,
    AD_ID        BIGINT                  NOT NULL,
    PRICE        INT                     NOT NULL,
    POSTING_TIME TIMESTAMP               NOT NULL       DEFAULT     CURRENT_TIMESTAMP);
    """

    cursor.execute(create_table_query)
    connection.commit()
    print("Table created successfully in PostgreSQL ")

except (Exception, psycopg2.DatabaseError) as error :
    print ("Error while creating PostgreSQL table", error)
finally:
    #closing database connection.
    if(connection):
        cursor.close()
        connection.close()
        print("PostgreSQL connection is closed")
