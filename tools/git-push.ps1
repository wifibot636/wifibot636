# git-push.ps1 - connect this repo to a remote and push main.
#
# Usage (PowerShell):
#   $env:CAR_EDC_GIT_URL   = 'https://github.com/<user>/car-edc.git'
#   $env:CAR_EDC_GIT_TOKEN = 'ghp_xxx'      # omit for SSH remotes
#   powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
#
# The token is NEVER written to .git/config or any file: it is spliced into a
# one-shot push URL only. The persisted "origin" URL stays clean.

[CmdletBinding()]
param(
    [string]$Remote = 'origin',
    [string]$Branch = 'main'
)

$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path -LiteralPath (Join-Path $repo '.git'))) {
    Write-Host "[FAIL] not a git repository: $repo" -ForegroundColor Red
    exit 2
}

$url   = $env:CAR_EDC_GIT_URL
$token = $env:CAR_EDC_GIT_TOKEN

if ([string]::IsNullOrWhiteSpace($url)) {
    Write-Host "[FAIL] CAR_EDC_GIT_URL is empty." -ForegroundColor Red
    Write-Host "       e.g. `$env:CAR_EDC_GIT_URL='https://github.com/<user>/car-edc.git'"
    exit 2
}

function Hide-Secret([string]$text, [string]$secret) {
    if ([string]::IsNullOrEmpty($secret)) { return $text }
    return $text.Replace($secret, '***')
}

Push-Location -LiteralPath $repo
try {
    # 1) persist a clean remote URL (no credentials inside)
    git remote get-url $Remote *> $null
    if ($LASTEXITCODE -eq 0) {
        git remote set-url $Remote $url
    } else {
        git remote add $Remote $url
    }
    if ($LASTEXITCODE -ne 0) { throw "git remote add/set-url failed" }
    Write-Host "[ok] remote '$Remote' -> $url"

    # 2) push
    $isSsh = $url -match '^(git@|ssh://)'
    if ($isSsh) {
        Write-Host "[..] ssh push (needs a private key in %USERPROFILE%\.ssh)"
        $out = & git push -u $Remote $Branch 2>&1
        $code = $LASTEXITCODE
    }
    elseif ([string]::IsNullOrWhiteSpace($token)) {
        Write-Host "[..] https push without token (will prompt for credentials)"
        $out = & git push -u $Remote $Branch 2>&1
        $code = $LASTEXITCODE
    }
    else {
        $u = [uri]$url
        $user = 'oauth2'
        if ($u.Host -like '*github.com') { $user = 'x-access-token' }
        $authUrl = '{0}://{1}:{2}@{3}{4}' -f $u.Scheme, $user,
                   [uri]::EscapeDataString($token), $u.Authority, $u.PathAndQuery
        Write-Host "[..] pushing to $($u.Scheme)://$($u.Authority)$($u.PathAndQuery) as '$user'"
        $out = & git push $authUrl "HEAD:refs/heads/$Branch" 2>&1
        $code = $LASTEXITCODE
        if ($code -eq 0) {
            # bind local branch to the clean remote so "git push" works next time
            git branch --set-upstream-to="$Remote/$Branch" $Branch *> $null
        }
    }

    $out | ForEach-Object { Hide-Secret ([string]$_) $token } | ForEach-Object { Write-Host $_ }

    if ($code -eq 0) {
        Write-Host "[ok] pushed $Branch to $Remote" -ForegroundColor Green
        Write-Host "     verify: git -C `"$repo`" log --oneline -1 origin/$Branch"
        exit 0
    }
    Write-Host "[FAIL] git push exited $code" -ForegroundColor Red
    Write-Host "       common causes: wrong URL / expired token / no write scope /"
    Write-Host "       empty repo not created yet / http proxy / TLS interception."
    exit $code
}
catch {
    Write-Host ("[FAIL] " + (Hide-Secret $_.Exception.Message $token)) -ForegroundColor Red
    exit 1
}
finally {
    Pop-Location
}
