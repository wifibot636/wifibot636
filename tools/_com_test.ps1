$p = 'COM3'
try {
  $sp = New-Object System.IO.Ports.SerialPort($p, 115200, [System.IO.Ports.Parity]::None, 8, [System.IO.Ports.StopBits]::One)
  $sp.ReadTimeout = 300
  $sp.Open()
  Start-Sleep -Milliseconds 700
  $s = $sp.ReadExisting()
  $sp.Close()
  $head = ''
  if ($s.Length -gt 0) { $head = $s.Substring(0, [Math]::Min($s.Length, 200)) }
  Write-Host ("OPEN_OK len={0} data={1}" -f $s.Length, ($head -replace "`r?`n", "|"))
} catch {
  Write-Host ("OPEN_FAIL " + $_.Exception.GetType().Name + " :: " + $_.Exception.Message)
}
