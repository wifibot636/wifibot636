param([string]$CodeFile,[int]$Timeout=180000)
$exe='E:\jlc\lceda-pro\lceda-pro.exe'
$sid=(Get-Content 'E:\6_harness\car-edc\hw\_probe\r6\sid.txt' -Raw).Trim()
& 'E:\6_harness\car-edc\hw\_probe\r6\inv.ps1' -Session $sid -CodeFile $CodeFile -Timeout $Timeout
