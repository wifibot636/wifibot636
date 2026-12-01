param([string]$Session,[string]$CodeFile,[int]$Timeout=180000)
$exe='E:\jlc\lceda-pro\lceda-pro.exe'
$out=(& $exe invoke --session $Session --code-file $CodeFile --ext-uuid eda --timeout $Timeout 2>&1 | Out-String)
$out
