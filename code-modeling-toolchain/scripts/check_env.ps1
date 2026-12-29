$ErrorActionPreference = 'SilentlyContinue'

$root = 'E:\工具\建模开源'
$repos = @(
    'mcp-for-blender',
    'blender-skills',
    'sketchup-mcp',
    'adai-sketchup-skill-mcp'
)

Write-Output '== Repositories =='
foreach ($repo in $repos) {
    $path = Join-Path $root $repo
    $exists = Test-Path -LiteralPath $path -PathType Container
    Write-Output ("{0}: {1}  {2}" -f $repo, $exists, $path)
}

Write-Output ''
Write-Output '== Commands =='
foreach ($name in @('python', 'node', 'git', 'uv', 'uvx')) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) {
        $exe = if ($cmd.Path) { $cmd.Path } else { $name }
        $version = & $exe --version 2>$null | Select-Object -First 1
        Write-Output ("{0}: {1} ({2})" -f $name, $exe, $version)
    }
    else {
        Write-Output ("{0}: NOT FOUND" -f $name)
    }
}

Write-Output ''
Write-Output '== Blender / SketchUp =='
$blender = (Get-Command blender -ErrorAction SilentlyContinue).Source
if (-not $blender) {
    $direct = @(
        'E:\SteamLibrary\steamapps\common\Blender\blender.exe'
    )
    $found = $direct | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if ($found) { $blender = $found }
}
if (-not $blender) {
    $roots = @(
        'C:\Program Files\Blender Foundation',
        'D:\Program Files\Blender Foundation',
        'E:\Program Files\Blender Foundation'
    )
    $found = Get-ChildItem -Path $roots -Recurse -Filter blender.exe -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $blender = $found.FullName }
}
Write-Output ("Blender: {0}" -f ($(if ($blender) { $blender } else { 'NOT FOUND' })))

$sketchup = $null
$runningSu = Get-Process SketchUp -ErrorAction SilentlyContinue | Select-Object -First 1
if ($runningSu -and $runningSu.Path) { $sketchup = $runningSu.Path }
if (-not $sketchup) {
    $direct = @(
        'E:\a\su2022\SketchUp.exe'
    )
    $found = $direct | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if ($found) { $sketchup = $found }
}
if (-not $sketchup) {
    $suRoots = @(
        'C:\Program Files\SketchUp',
        'C:\Program Files (x86)\SketchUp',
        'D:\Program Files\SketchUp',
        'E:\Program Files\SketchUp'
    )
    $found = Get-ChildItem -Path $suRoots -Recurse -Filter SketchUp.exe -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $sketchup = $found.FullName }
}
Write-Output ("SketchUp: {0}" -f ($(if ($sketchup) { $sketchup } else { 'NOT FOUND' })))

Write-Output ''
Write-Output '== Port 9876 =='
$listener = Get-NetTCPConnection -LocalPort 9876 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($listener) {
    Write-Output ("LISTENING pid={0}" -f $listener.OwningProcess)
}
else {
    Write-Output 'not listening'
}