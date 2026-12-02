
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Add-Content -Path "$PSScriptRoot\collection.log" -Value "$timestamp | STARTED | Scheduled script launched"
try {
    $response = Invoke-RestMethod `
        -Method Post `
        -Uri "http://localhost:8000/collect" `
        -TimeoutSec 15

    $message = "$timestamp | SUCCESS | Snapshot collected"

    Add-Content -Path "$PSScriptRoot\collection.log" -Value $message
}
catch {
    $message = "$timestamp | ERROR | $($_.Exception.Message)"

    Add-Content -Path "$PSScriptRoot\collection.log" -Value $message
}