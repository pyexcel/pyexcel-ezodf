coverage run --source=ezodf -m pytest tests
coverage report --show-missing
# && flake8 . --exclude=.moban.d --builtins=unicode,xrange,long
