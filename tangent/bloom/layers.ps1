param(
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
    [string]$Folder = 'master',
    [ValidateSet('Check','Hero','Insert','Chalk')][string]$View = 'Check',
    [int]$Width = 0,
    [int]$Samples = 0,
    [string[]]$Frames = @(),
    [int]$Threads = 5,
    [switch]$Resume
)
$ErrorActionPreference = 'Stop'
$scene = Join-Path $PSScriptRoot "$Folder\Bloom.blend"
$renderer = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\shared\printroll.py'))
if (-not (Test-Path -LiteralPath $scene -PathType Leaf)) { throw "No scene at $scene" }
if ($Width -le 0) { $Width=if ($View -eq 'Chalk') { 1280 } else { 1920 } }
if ($Width -lt 64 -or $Width % 128 -ne 0) { throw 'Choose a multiple of 128 for an even 64 by 27 gate.' }
if ($Threads -lt 1) { throw 'Provide a positive thread count.' }
$output = '../proof_hero'
$env:BAKE='0'
$env:SAVE_BLEND='0'
$env:DEVICE='CPU'
$env:DENOISE_GPU='0'
$env:OMP_NUM_THREADS=[string]$Threads
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:WIDTH=[string]$Width
$env:DEPTH='8'
$env:SHUTTER='.31'
$env:PRINT_CAMERA=''
$env:SKIP_EXISTING = if ($Resume) { '1' } else { '0' }
$range='0:336'
switch ($View) {
    'Check' {
        $renderer=Join-Path $PSScriptRoot 'check_pack.py'
        $range='0'
    }
    'Insert' {
        $env:PRINT_CAMERA='Insert'
        $output='../proof_insert'
        $range='168:264'
    }
    'Chalk' {
        $renderer=Join-Path $PSScriptRoot 'chalk.py'
        $output='../clay_roll'
        $range='140:260'
    }
}
if ($Samples -le 0) {
    $Samples=if ($View -eq 'Chalk') { 10 } else { 72 }
}
if ($Frames.Count -eq 0) { $Frames=@($range) }
$env:FRAME_DIR=$output
$env:SPP=[string]$Samples
& $Blender -b $scene -t $Threads -noaudio --python-exit-code 1 --python-expr "import sys;sys.dont_write_bytecode=True" --python $renderer -- @Frames
if ($LASTEXITCODE -ne 0) { throw "Blender returned $LASTEXITCODE" }
