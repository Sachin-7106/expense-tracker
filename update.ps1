# Checks Docker Hub every 60 seconds and restarts the app when a new image exists.
# Stop with Ctrl + C.
Set-Location $PSScriptRoot
while ($true) {
    docker compose pull --quiet
    if ($LASTEXITCODE -eq 0) {
        docker compose up -d   # only recreates the container if the image changed
    } else {
        Write-Host "Could not pull the image. Will try again."
    }
    Start-Sleep -Seconds 60
}
