# -*- coding: utf-8 -*-
import psycopg2
from psycopg2 import Error
from psycopg2.extras import RealDictCursor
import os


class Database:
    DB_USERNAME_VAR = 'ELEPHANTSQL_USER'
    DB_PASSWORD_VAR = 'ELEPHANTSQL_PASSWORD'
    HOST_URL = 'hattie.db.elephantsql.com'
    DB_NAME = 'xnwhzlfi'

    def __init__(self):
        username = os.environ.get(self.DB_USERNAME_VAR)
        password = os.environ.get(self.DB_PASSWORD_VAR)

        if username is None or password is None:
            raise Exception("Username or password for database was not found. Please define ELEPHANTSQL_USER and ELEPHANTSQL_PASSWORD global variables.")

        self.connection = psycopg2.connect(user=username, password=password, host=self.HOST_URL, database=self.DB_NAME)
        self.instance_id = 0


    def create_instance_table(self, instance_id):
        create_table_query = f"""
            CREATE TABLE ad_{instance_id}
            (ID          INT     PRIMARY KEY     GENERATED ALWAYS AS IDENTITY,
            AD_ID        BIGINT                  NOT NULL,
            PRICE        INT                     NOT NULL,
            POSTING_TIME TIMESTAMP               NOT NULL       DEFAULT     CURRENT_TIMESTAMP);
            """
        with self.connection.cursor() as cursor:
            cursor.execute(create_table_query)
            self.connection.commit()
            self.instance_id = instance_id
            return True
        return False

    def fetch_ids_from_db(self):
        return self.select(table=f"ad_{self.instance_id}")

    
    def push_new_ads(self, new_ads):
        for ad in new_ads:
            self.insert(table=f"ad_{self.instance_id}", columns=["ad_id", "price"], values=[ad["Id"], ad["Price"]])

    
    def remove_ids_from_db(self, ids):
        for id in ids:
            self.remove(table=f"ad_{self.instance_id}", id=id)

    
    def select(self, table, columns=["*"]):
        sql_select = f"""
        SELECT
        {",".join([col for col in columns])}
        FROM
        {table}
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql_select)
            results_dict = cursor.fetchall()

            return True, results_dict
        return False, None


    def insert(self, table, values, columns):
        sql_insert = f"""
        INSERT INTO {table} ({",".join([col for col in columns])})
        VALUES ({",".join([str(val) for val in values])})
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql_insert)
            self.connection.commit()

    
    def remove(self, table, id):
        sql_delete = f"""
        DELETE FROM {table}
        WHERE id = {id};
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql_delete)
            self.connection.commit()


if __name__ == "__main__":
    print("Not runnable")