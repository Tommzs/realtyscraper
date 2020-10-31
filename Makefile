init:
	pipenv install -r requirements.txt

test:
	pipenv run nosetests test
