param(
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
    [string]$Folder = 'master'
)
$ErrorActionPreference = 'Stop'
$env:DEVICE = 'CPU'
$env:DENOISE_GPU = '0'
$env:OMP_NUM_THREADS = '5'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:WIDTH = '1920'
$env:SPP = '72'
$env:MINSPP = '16'
$env:THRESHOLD = '.014'
$env:DEPTH = '16'
$env:SHUTTER = '.31'
$env:SUBFRAMES = '335'
$env:FRAME_DIR = $Folder
$env:NEGATIVE = 'Bloom'
$env:BAKE = '1'
$env:FAVORITE = '228'
$env:CHECK_BAKE = '1'
$env:INSERT = '0'
$env:FLOWERS = '1'
$env:PLANTING = '1'
$env:CHECK_COMPOSITION = '0'
& $Blender -b -t 5 -noaudio --python-exit-code 1 --python (Join-Path $PSScriptRoot 'scene.py') -- 0
if ($LASTEXITCODE -ne 0) { throw "Blender returned $LASTEXITCODE" }
