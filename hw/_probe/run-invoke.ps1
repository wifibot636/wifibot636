# 帮助脚本：打开 headless 会话（可选 --path），在会话里跑一个 JS 文件，输出 JSON，然后关闭会话
param(
  [Parameter(Mandatory = $true)][string]$CodeFile,
  [string]$ProjPath = '',
  [string]$ExtUuid = 'eda',
  [int]$Timeout = 120000,
  [switch]$KeepSession
)
$ErrorActionPreference = 'Stop'
$exe = 'E:\jlc\lceda-pro\lceda-pro.exe'

if ($ProjPath) {
  $open = (& $exe open --path $ProjPath --headless 2>&1 | Out-String)
} else {
  $open = (& $exe open --headless 2>&1 | Out-String)
}
$j = $null
try { $j = $open | ConvertFrom-Json } catch { throw "open returned non-JSON: $open" }
if (-not $j.ok) { throw "open failed: $open" }
$sid = $j.value.sessionId
Write-Host "sid=$sid"
if ($KeepSession) { $sid | Set-Content -Path "$env:TEMP\lceda-sid.txt" -NoNewline }

try {
  $inv = (& $exe invoke --session $sid --code-file $CodeFile --ext-uuid $ExtUuid --timeout $Timeout 2>&1 | Out-String)
  Write-Output $inv
}
finally {
  if (-not $KeepSession) {
    (& $exe session close --session $sid 2>&1 | Out-String) | Out-Null
  }
}
