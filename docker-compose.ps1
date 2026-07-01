param()

Write-Host "Starting Docker Compose development environment..."
docker compose -f docker-compose.yml -f docker-compose.override.yml up --build
