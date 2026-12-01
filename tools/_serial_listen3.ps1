$logPath = 'E:\6_harness\car-edc\f4-preview\serial_log3.txt'
$port = 'COM3'
$baud = 115200
$seconds = 1800

$fs = $null
$sw = $null
try {
  $fs = [System.IO.File]::Open($logPath, [System.IO.FileMode]::Append, [System.IO.FileAccess]::Write, [System.IO.FileShare]::ReadWrite)
  $sw = New-Object System.IO.StreamWriter($fs, (New-Object System.Text.UTF8Encoding($false)))
  $sw.AutoFlush = $true
} catch {
  Write-Host ("LOG_OPEN_FAIL: " + $_.Exception.Message)
  exit 1
}

$deadline = (Get-Date).AddSeconds($seconds)
$sp = $null
while ((Get-Date) -lt $deadline) {
  if ($null -eq $sp) {
    try {
      $sp = New-Object System.IO.Ports.SerialPort($port, $baud, [System.IO.Ports.Parity]::None, 8, [System.IO.Ports.StopBits]::One)
      $sp.ReadTimeout = 200
      $sp.Open()
      Write-Host ("PORT_OPEN " + (Get-Date).ToString('HH:mm:ss'))
    } catch {
      $sp = $null
      Start-Sleep -Milliseconds 800
      continue
    }
  }
  try {
    $s = $sp.ReadExisting()
    if ($s.Length -gt 0) { $sw.Write($s) }
  } catch {
    try { $sp.Close() } catch {}
    $sp = $null
  }
  Start-Sleep -Milliseconds 25
}
if ($null -ne $sp) { try { $sp.Close() } catch {} }
try { $sw.Flush(); $sw.Close() } catch {}
Write-Host "listen done"

