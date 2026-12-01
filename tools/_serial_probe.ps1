# 自动探测板子 CDC 口并录制（板子运行后约 1s 内锁定到有数据的端口）
$log = "E:\6_harness\car-edc\f4-preview\serial_log3.txt"
$deadline = (Get-Date).AddSeconds(240)
$sw = $null; $sp = $null; $cur = $null
$mode = 115200
while ((Get-Date) -lt $deadline) {
  if ($null -eq $sp) {
    foreach ($p in [System.IO.Ports.SerialPort]::GetPortNames()) {
      try {
        $test = New-Object System.IO.Ports.SerialPort $p,$mode,([System.IO.Ports.Parity]::None),8,([System.IO.Ports.StopBits]::One)
        $test.ReadTimeout = 200
        $test.Open()
        Start-Sleep -Milliseconds 900
        $txt = $test.ReadExisting()
        $test.Close()
        if ($txt.Length -gt 0) {
          $sp = New-Object System.IO.Ports.SerialPort $p,$mode,([System.IO.Ports.Parity]::None),8,([System.IO.Ports.StopBits]::One)
          $sp.ReadTimeout = 200
          $sp.Open()
          $cur = $p
          if ($null -eq $sw) { $sw = New-Object System.IO.StreamWriter($log, $false, [System.Text.Encoding]::UTF8) }
          $sw.Write($txt); $sw.Flush()
          break
        }
      } catch { }
    }
    if ($null -eq $sp) { Start-Sleep -Milliseconds 600 }
  } else {
    try {
      $s = $sp.ReadExisting()
      if ($s.Length -gt 0) { $sw.Write($s); $sw.Flush() }
    } catch {
      try { $sp.Close() } catch {}
      $sp = $null
    }
    Start-Sleep -Milliseconds 25
  }
}
if ($null -ne $sp) { try { $sp.Close() } catch {} }
if ($null -ne $sw) { $sw.Close() }
Write-Host "probe-recording done, port was $cur"
