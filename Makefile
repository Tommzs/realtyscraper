init:
	pipenv install -r requirements.txt

test:
	pipenv run nosetests test

run_test_db:
	sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"
	sudo -u postgres psql -c "CREATE DATABASE testdb;"
	sudo -u postgres psql -c "ALTER DATABASE testdb SET TIMEZONE TO 'UTC';"
	pipenv run python db/config_test_local_db.py
