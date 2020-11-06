import psycopg2
from psycopg2 import Error

try:
    connection = psycopg2.connect(user="postgres", password="postgres", host="localhost", port="5432", database="testdb")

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