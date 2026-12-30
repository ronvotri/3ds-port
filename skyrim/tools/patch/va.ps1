# Viet hoa Skyrim 3DS. Lan dau tai bo chuyen doi chinh thuc cua tac gia port (khoang 95 MB).
param([string]$Game, [string]$VietHoa)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ProgressPreference = 'SilentlyContinue'
$root = $PSScriptRoot
$url = 'https://github.com/ponuno/OpenSK-New3DS/releases/download/0.3/OpenSK-3DS-Windows-x64.zip'
$sha = 'd3075c4eb9157a8b4668dba8b8ad7255051f7a35fca48e30a8e09704301d23c7'
if (-not $Game) { $Game = Read-Host 'Kéo thư mục game Skyrim Special Edition vào đây rồi nhấn Enter' }
if (-not $VietHoa) { $VietHoa = Read-Host 'Kéo thư mục gói Việt hóa vào đây (không có thì chỉ nhấn Enter)' }
$Game = $Game.Trim().Trim('"')
$VietHoa = $VietHoa.Trim().Trim('"')
if (-not (Test-Path (Join-Path $root 'OpenSK-3DS\va-xong'))) {
    $zip = Join-Path $root 'OpenSK-goc.zip'
    if (-not (Test-Path $zip) -or (Get-FileHash $zip).Hash -ne $sha) {
        Write-Host 'Đang tải bộ chuyển đổi (95 MB)...'
        [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
        Invoke-WebRequest $url -OutFile $zip -UseBasicParsing
    }
    if ((Get-FileHash $zip).Hash -ne $sha) { throw 'File tải về không đúng, thử chạy lại.' }
    Expand-Archive $zip $root -Force
    Copy-Item (Join-Path $root 'va\*') (Join-Path $root 'OpenSK-3DS') -Recurse -Force
    New-Item -ItemType File (Join-Path $root 'OpenSK-3DS\va-xong') -Force | Out-Null
}
& (Join-Path $root 'OpenSK-3DS\python\python.exe') -X utf8 (Join-Path $root 'va.py') $Game $VietHoa
if ($LASTEXITCODE) { throw 'Chưa xong. Xem dòng lỗi ở trên.' }
