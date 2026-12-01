# =============================================================================
#  build.ps1 - one click arm-none-eabi-gcc build for the F4_LCD Keil project
#              (STM32F411CEU6, mirrors MDK-ARM/F4_LCD.uvprojx)
#
#  Usage (from anywhere):
#      powershell -ExecutionPolicy Bypass -File .\build.ps1            # build
#      powershell -ExecutionPolicy Bypass -File .\build.ps1 -Clean     # clean+build
#      powershell -ExecutionPolicy Bypass -File .\build.ps1 -Jobs 8    # parallel jobs
#
#  Outputs:  build-gcc\build\F4_LCD.elf / .bin / .hex / .map
#            build-gcc\build.log   (full log of the last run)
# =============================================================================

[CmdletBinding()]
param(
    [switch]$Clean,
    [int]$Jobs = 0,
    [switch]$NoLog
)

$ErrorActionPreference = 'Continue'

$BUILD_DIR = $PSScriptRoot
if (-not $BUILD_DIR) { $BUILD_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path }

# --- toolchain locations (as installed on this PC) ---------------------------
$GCC_BIN  = 'D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin'
$MAKE_BIN = 'D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin'

$MAKE = Join-Path $MAKE_BIN 'make.exe'
$GCC  = Join-Path $GCC_BIN  'arm-none-eabi-gcc.exe'
$SIZE = Join-Path $GCC_BIN  'arm-none-eabi-size.exe'

$missing = @()
foreach ($p in @($MAKE, $GCC, $SIZE)) {
    if (-not (Test-Path -LiteralPath $p)) { $missing += $p }
}
if ($missing.Count -gt 0) {
    Write-Host 'ERROR: toolchain not found:' -ForegroundColor Red
    $missing | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
    Write-Host 'Check the GCC_BIN / MAKE_BIN paths at the top of build.ps1.'
    exit 1
}

# make spawns sh.exe/mkdir.exe/rm.exe from MAKE_BIN -> put both tool dirs on PATH
$env:PATH = "$MAKE_BIN;$GCC_BIN;$env:PATH"

if ($Jobs -le 0) { $Jobs = [Environment]::ProcessorCount }
if ($Jobs -lt 1) { $Jobs = 1 }

$logPath = Join-Path $BUILD_DIR 'build.log'
if (Test-Path -LiteralPath $logPath) { Remove-Item -LiteralPath $logPath -Force }

# NOTE: -j must not be combined with the 'clean' goal in one make run: make
#       would start clean and all in parallel and delete build/ while linking.
#       So clean is always a separate sequential make invocation.
$cleanArgs = @('-C', $BUILD_DIR, 'clean')
$makeArgs  = @('-C', $BUILD_DIR, "-j$Jobs", 'all')

Write-Host ''
Write-Host '=== F4_LCD / STM32F411CEU6 - arm-none-eabi-gcc build ==='
Write-Host "  make : $MAKE"
Write-Host "  gcc  : $GCC"
& $GCC --version | Select-Object -First 1 | ForEach-Object { Write-Host "  ver  : $_" }
Write-Host "  dir  : $BUILD_DIR"
Write-Host "  jobs : $Jobs"
Write-Host ''

$sw = [System.Diagnostics.Stopwatch]::StartNew()
if ($Clean) {
    Write-Host '  clean : removing build directory'
    if ($NoLog) {
        & $MAKE @cleanArgs 2>&1 | ForEach-Object { Write-Host $_ }
    } else {
        & $MAKE @cleanArgs 2>&1 | Tee-Object -FilePath $logPath | ForEach-Object { Write-Host $_ }
    }
    if ($LASTEXITCODE -ne 0) {
        Write-Host "=== BUILD FAILED (make clean exit code $LASTEXITCODE) ===" -ForegroundColor Red
        exit $LASTEXITCODE
    }
    Write-Host ''
}
if ($NoLog) {
    & $MAKE @makeArgs 2>&1 | ForEach-Object { Write-Host $_ }
} else {
    & $MAKE @makeArgs 2>&1 | Tee-Object -FilePath $logPath -Append | ForEach-Object { Write-Host $_ }
}
$rc = $LASTEXITCODE
$sw.Stop()

Write-Host ''
if ($rc -ne 0) {
    Write-Host "=== BUILD FAILED (make exit code $rc, $([math]::Round($sw.Elapsed.TotalSeconds,1)) s) ===" -ForegroundColor Red
    if (-not $NoLog) { Write-Host "full log: $logPath" }
    exit $rc
}

$elf = Join-Path $BUILD_DIR 'build\F4_LCD.elf'
$bin = Join-Path $BUILD_DIR 'build\F4_LCD.bin'
$hex = Join-Path $BUILD_DIR 'build\F4_LCD.hex'

Write-Host '=== BUILD OK ===' -ForegroundColor Green
Write-Host "  elapsed : $([math]::Round($sw.Elapsed.TotalSeconds,1)) s"
Write-Host '  outputs :'
foreach ($f in @($elf, $bin, $hex)) {
    if (Test-Path -LiteralPath $f) {
        $len = (Get-Item -LiteralPath $f).Length
        Write-Host ("    {0,-42} {1,10} bytes" -f $f, $len)
    }
}
Write-Host ''
Write-Host '  size (elf):'
& $SIZE $elf
if (-not $NoLog) { Write-Host "`n  full log: $logPath" }
exit 0
