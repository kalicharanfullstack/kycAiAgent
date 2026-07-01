param()

Write-Host "Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .

Write-Host "Running tests..."
python -m pytest -q

Write-Host "Done."
