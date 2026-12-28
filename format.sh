isort $(find pyexcel_ezodf -name "*.py"|xargs echo) $(find tests -name "*.py"|xargs echo)
black -l 79 pyexcel_ezodf
black -l 79 tests
