$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

function Have($name) {
    return [bool](Get-Command $name -ErrorAction SilentlyContinue)
}

Write-Host "ytgrab setup"
Write-Host ""

$py = $null
if (Have "py") { $py = "py" }
elseif (Have "python") { $py = "python" }
elseif (Have "python3") { $py = "python3" }
else {
    Write-Host "python 3.10+ is missing."
    Write-Host "install it from https://www.python.org/downloads/"
    Write-Host "tick 'Add python.exe to PATH', then run install.cmd again."
    exit 1
}

Write-Host "pip packages"
if ($py -eq "py") {
    & py -3 -m pip install -r "$root\requirements.txt"
} else {
    & $py -m pip install -r "$root\requirements.txt"
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (Have "winget") {
    if (-not (Have "yt-dlp")) {
        Write-Host "installing yt-dlp"
        winget install --id yt-dlp.yt-dlp -e --accept-package-agreements --accept-source-agreements --scope user
    }
    if (-not (Have "ffmpeg")) {
        Write-Host "installing ffmpeg"
        winget install --id yt-dlp.FFmpeg -e --accept-package-agreements --accept-source-agreements --scope user
    }
} else {
    if (-not (Have "yt-dlp") -or -not (Have "ffmpeg")) {
        Write-Host "install yt-dlp and ffmpeg and put them on PATH"
        Write-Host "https://github.com/yt-dlp/yt-dlp"
        Write-Host "https://ffmpeg.org/download.html"
    }
}

$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (-not $userPath) { $userPath = "" }
if ($userPath -notlike "*$root*") {
    $joined = if ($userPath.TrimEnd(";")) { "$($userPath.TrimEnd(';'));$root" } else { $root }
    [Environment]::SetEnvironmentVariable("Path", $joined, "User")
    Write-Host "added to PATH: $root"
}

Write-Host ""
Write-Host "done. close this window, open a new cmd, then:"
Write-Host "  ytgrab"
