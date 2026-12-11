@echo off
echo Running all pytest tests...
uv run pytest > all_pytest.txt 2>&1

echo.
echo Running check.py...
uv run check.py > check_py.txt 2>&1

echo.
echo Getting approval links and testing decide...
uv run python -c "import approvals; c=approvals.waiting_claims(); print('Approve:', c[0]['links']['approve_link']) if c else print('No claims')" > link.txt 2>&1

echo.
echo Done! Check the output files.
