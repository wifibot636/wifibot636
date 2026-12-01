# 烧录 v3.1 日志修复版，随后通过 CDC 行命令做无器件自检
$ErrorActionPreference = 'Continue'
$cli = "D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.win32_2.2.0.202409170845\tools\bin\STM32_Programmer_CLI.exe"
$hex = "E:\6_harness\car-edc\f4-preview\f4_vcp_dash_v31_i2s.hex"

Write-Host "=== flash ==="
& $cli -c port=SWD mode=UR -w $hex -v -rst 2>&1 |
    Select-String -Pattern "Error|verified|Download complete|Device name|Size|MCU Reset" | Select-Object -First 8

Start-Sleep -Milliseconds 2200

Write-Host "=== find data port ==="
$sp = $null
$portName = $null
for ($try = 0; $try -lt 12 -and $null -eq $sp; $try++) {
    foreach ($p in [System.IO.Ports.SerialPort]::GetPortNames()) {
        $cand = New-Object System.IO.Ports.SerialPort($p,115200,[System.IO.Ports.Parity]::None,8,[System.IO.Ports.StopBits]::One)
        $cand.ReadTimeout = 200
        try { $cand.Open() } catch { continue }
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        $txt = ""
        while ($sw.ElapsedMilliseconds -lt 700) {
            try { $txt += $cand.ReadExisting() } catch {}
            Start-Sleep -Milliseconds 30
        }
        if ($txt.Length -gt 0) {
            $sp = $cand; $portName = $p
            Write-Host ("PORT " + $p + " data=" + $txt.Length)
            Write-Host ($txt -replace "`r","<CR>")
            break
        }
        $cand.Close()
    }
    if ($null -eq $sp) { Start-Sleep -Milliseconds 500 }
}

if ($null -eq $sp) { Write-Host "NO DATA PORT"; exit 0 }

function Send-Cmd([string]$cmd) {
    Write-Host ("----- > " + $cmd + " -----")
    try { $sp.Write($cmd + "`r`n") } catch { Write-Host ("WRITE FAIL " + $_.Exception.Message); return }
    Start-Sleep -Milliseconds 450
    try { $r = $sp.ReadExisting(); Write-Host ($r -replace "`r","<CR>") } catch { Write-Host ("READ FAIL " + $_.Exception.Message) }
}

Start-Sleep -Milliseconds 800
try { $boot = $sp.ReadExisting(); if ($boot.Length -gt 0) { Write-Host "----- boot banner -----"; Write-Host ($boot -replace "`r","<CR>") } } catch {}

Send-Cmd "i2s?"
Send-Cmd "boot?"
Send-Cmd "tone off"
Send-Cmd "i2s?"
Send-Cmd "tone on"
Start-Sleep -Milliseconds 600
try { $tail = $sp.ReadExisting(); if ($tail.Length -gt 0) { Write-Host "----- tail -----"; Write-Host ($tail -replace "`r","<CR>") } } catch {}

try { $sp.Close() } catch {}
Write-Host ("DONE port=" + $portName)
