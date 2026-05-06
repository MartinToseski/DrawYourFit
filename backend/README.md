In Powershell, run:
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

In IDE terminal run:
poetry install

To test the model run these commands in different terminals
poetry run python manage.py runserver
poetry run python tests/test_connection.py