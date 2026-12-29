param([Parameter(Mandatory)][string]$Device)
$ErrorActionPreference = 'Stop'

function Read-Setting([string]$Name) {
  foreach ($scope in 'Process','User','Machine') {
    $value = [Environment]::GetEnvironmentVariable($Name, $scope)
    if (![string]::IsNullOrWhiteSpace($value)) { return $value.Trim() }
  }
  throw "Missing $Name"
}

$base = (Read-Setting 'HUOSHAN_URL').TrimEnd('/') -replace '/chat/completions$', ''
if ($base -notmatch '^https://[a-zA-Z0-9.-]+\.(volceapi\.com|volces\.com)/[a-zA-Z0-9/_-]+$') {
  throw 'Expected a Volcano HTTPS API base URL'
}
$key = Read-Setting 'HUOSHAN_KEY'
$response = Invoke-RestMethod -Uri "$base/models" -Headers @{Authorization="Bearer $key"} -TimeoutSec 20 -MaximumRedirection 0
$models = @($response.data | Where-Object {
  $_.input_modalities -contains 'image' -and $_.output_modalities -contains 'text' -and
  $_.supported_protocols -contains 'chat' -and $_.id -match '^[a-zA-Z0-9._/-]+$'
} | Select-Object -ExpandProperty id -Unique)
if (!$models.Count) { throw 'No compatible image chat models' }

# hdc -b targets only this debug application's private cache. Never stage in shared device storage.
$tmp = [IO.Path]::GetTempFileName()
try {
  $payload = @{endpoint="$base/chat/completions"; token=$key; models=$models} | ConvertTo-Json -Compress
  [IO.File]::WriteAllText($tmp, $payload, [Text.UTF8Encoding]::new($false))
  $result = & hdc -t $Device file send -b com.ux.markpicker $tmp data/storage/el2/base/cache/volcano.json
  if ($LASTEXITCODE -ne 0 -or "$result" -notmatch 'FileTransfer finish') { throw 'Debug configuration transfer failed' }
  Write-Output "Synced $($models.Count) visual models"
} finally {
  [IO.File]::Delete($tmp)
}
