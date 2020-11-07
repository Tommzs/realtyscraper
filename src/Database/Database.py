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


    def fetch_ids_from_db(self):
        return self.select(table="ad")

    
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
        
            if len(results_dict) > 0:
                return True, results_dict
            else:
                return False, None


if __name__ == "__main__":
    print("Not runnable")