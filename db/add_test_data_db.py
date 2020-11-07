import psycopg2
from psycopg2 import Error

import os

connection = False

try:
    connection = psycopg2.connect(user=os.environ.get('ELEPHANTSQL_USER'), password=os.environ.get('ELEPHANTSQL_PASSWORD'), host="hattie.db.elephantsql.com", database="xnwhzlfi")

    cursor = connection.cursor()

    for i in [[2, "2017-06-15 09:34:21"], [5, "2017-06-17 07:54:20"]]:
        insert_data_query = f"""
        INSERT INTO ad (ad_id, posting_date)
        VALUES ({i[0]}, '{i[1]}');
        """
        cursor.execute(insert_data_query)

    connection.commit()
    print("Data added successfully into database")

except (Exception, psycopg2.DatabaseError) as error :
    print ("Error while inserting data to database: ", error)
finally:
    #closing database connection.
    if(connection):
        cursor.close()
        connection.close()
        print("PostgreSQL connection is closed")
