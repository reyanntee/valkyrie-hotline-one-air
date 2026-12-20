param(
    [string]$BaseUrl = "http://127.0.0.1:18780",
    [string]$OutputPath = "",
    [string]$StartAtCase = ""
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Suite = Get-Content -LiteralPath (Join-Path $PSScriptRoot "conversation_suite_v1.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$Models = @("nemotron-3.5-bolt:e4b", "gemma4:e4b")
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $stamp = [DateTime]::UtcNow.ToString("yyyyMMdd_HHmmss")
    $OutputPath = Join-Path (Join-Path $Root "data") "conversation_suite_v1_results_$stamp.json"
}
$script:OutputPath = $OutputPath
$script:RunData = [ordered]@{
    schema_version = 1; suite_id = $Suite.suite_id; started_at = [DateTime]::UtcNow.ToString("o")
    base_url = $BaseUrl; settings = $Suite.shared_settings; results = @(); failures = @()
}
function Save-Run {
    $json = $script:RunData | ConvertTo-Json -Depth 16
    [IO.File]::WriteAllText($script:OutputPath, $json, [Text.UTF8Encoding]::new($false))
}
$before = Invoke-RestMethod -Uri "$BaseUrl/api/status" -TimeoutSec 10
foreach ($model in $Models) {
    if (@($before.inference.available_models) -notcontains $model) { throw "Required model is not installed: $model" }
}
Write-Host "Suite: $($Suite.title) ($($Suite.tests.Count) cases)"
Write-Host "Models run in matched pairs; each request uses the existing 4K/64-token Model Lab settings."
$startReached = [string]::IsNullOrWhiteSpace($StartAtCase)
foreach ($test in $Suite.tests) {
    if (-not $startReached) {
        if ($test.id -ne $StartAtCase) { continue }
        $startReached = $true
    }
    foreach ($model in $Models) {
        Write-Host ""
        Write-Host "[$($test.id)] $model"
        $payload = @{ model = $model; prompt = [string]$test.prompt; reference_excerpt = [string]$test.reference_excerpt }
        $bytes = [Text.Encoding]::UTF8.GetBytes(($payload | ConvertTo-Json -Depth 8 -Compress))
        try {
            $response = Invoke-RestMethod -Uri "$BaseUrl/api/lab/test" -Method Post -ContentType "application/json; charset=utf-8" -Body $bytes -TimeoutSec 300
        } catch {
            $script:RunData.failures += [ordered]@{ test_id = $test.id; model = $model; error = $_.Exception.Message }
            Save-Run
            throw
        }
        $released = $false
        for ($i = 0; $i -lt 15; $i++) {
            Start-Sleep -Seconds 1
            $state = Invoke-RestMethod -Uri "$BaseUrl/api/status" -TimeoutSec 10
            if (-not $state.inference.loaded -and @($state.inference.loaded_models).Count -eq 0) { $released = $true; break }
        }
        $item = [ordered]@{
            test_id = $test.id; category = $test.category; model = $model
            run_id = $response.result.run_id; created_at = $response.result.created_at
            response = $response.result.response; metrics = $response.result.metrics
            unloaded_after_test = $released
        }
        $script:RunData.results += $item
        Save-Run
        Write-Host "Response: $($item.response)"
        Write-Host ("Load {0}s | Generate {1}s | {2} tok/s | unloaded={3}" -f $item.metrics.load_seconds,$item.metrics.generation_seconds,$item.metrics.tokens_per_second,$released)
        if (-not $released) { throw "Model did not unload after $($test.id) / $model; stopping before the next model request." }
    }
}
$script:RunData.completed_at = [DateTime]::UtcNow.ToString("o")
Save-Run
Write-Host ""
Write-Host "Completed $($script:RunData.results.Count) model runs with $($script:RunData.failures.Count) failures."
Write-Host "Results saved to: $OutputPath"