# =============================================================================
#  build.ps1 - one click arm-none-eabi-gcc build for the vendor 1.47" demo
#              (STM32F411CEU6, mirrors LCD_1.47inch\MDK-ARM\STM32F411CEU6.uvprojx)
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
$ROOT = Split-Path -Parent $BUILD_DIR
$TARGET = 'f4_kit_147'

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
    exit 1
}

$env:PATH = "$MAKE_BIN;$GCC_BIN;$env:PATH"

if ($Jobs -le 0) { $Jobs = [Environment]::ProcessorCount }
if ($Jobs -lt 1) { $Jobs = 1 }

$logPath = Join-Path $BUILD_DIR 'build.log'
if (Test-Path -LiteralPath $logPath) { Remove-Item -LiteralPath $logPath -Force }

$cleanArgs = @('-C', $BUILD_DIR, 'clean')
$makeArgs  = @('-C', $BUILD_DIR, "-j$Jobs", 'all')

Write-Host ''
Write-Host '=== f4_kit_147 / STM32F411CEU6 - vendor 1.47" demo, gcc build ==='
Write-Host "  root : $ROOT"
Write-Host "  make : $MAKE"
Write-Host "  gcc  : $GCC"
& $GCC --version | Select-Object -First 1 | ForEach-Object { Write-Host "  ver  : $_" }
Write-Host ''

$sw = [System.Diagnostics.Stopwatch]::StartNew()
if ($Clean) {
    Write-Host '  clean : removing build directory'
    & $MAKE @cleanArgs 2>&1 | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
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

$elf = Join-Path $BUILD_DIR "build\$TARGET.elf"
$bin = Join-Path $BUILD_DIR "build\$TARGET.bin"
$hex = Join-Path $BUILD_DIR "build\$TARGET.hex"

Write-Host '=== BUILD OK ===' -ForegroundColor Green
Write-Host "  elapsed : $([math]::Round($sw.Elapsed.TotalSeconds,1)) s"
foreach ($f in @($elf, $bin, $hex)) {
    if (Test-Path -LiteralPath $f) {
        Write-Host ("    {0,-52} {1,10} bytes" -f $f, (Get-Item -LiteralPath $f).Length)
    }
}
Write-Host ''
Write-Host '  size (elf):'
& $SIZE $elf
exit 0
