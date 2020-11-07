import psycopg2
from psycopg2 import Error

try:
    connection = psycopg2.connect(user="postgres", password="postgres", host="localhost", port="5432", database="testdb")

    cursor = connection.cursor()

    create_table_query = """
    CREATE TABLE ad
    (ID          INT     PRIMARY KEY     GENERATED ALWAYS AS IDENTITY,
    AD_ID        INT                     NOT NULL,
    POSTING_DATE DATE                    NOT NULL       DEFAULT     CURRENT_DATE);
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
