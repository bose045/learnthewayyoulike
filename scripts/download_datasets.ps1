param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot)
)

$raw = Join-Path $Root "datasets\raw"
$extracted = Join-Path $Root "datasets\extracted"

New-Item -ItemType Directory -Force -Path $raw | Out-Null
New-Item -ItemType Directory -Force -Path $extracted | Out-Null

$downloads = @(
    @{
        Url = "https://github.com/exercism/problem-specifications/archive/refs/heads/main.zip"
        Out = "exercism_problem_specifications_main.zip"
    },
    @{
        Url = "https://github.com/exercism/python/archive/refs/heads/main.zip"
        Out = "exercism_python_main.zip"
    },
    @{
        Url = "https://github.com/exercism/cpp/archive/refs/heads/main.zip"
        Out = "exercism_cpp_main.zip"
    },
    @{
        Url = "https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl"
        Out = "mbpp.jsonl"
    },
    @{
        Url = "https://raw.githubusercontent.com/google-research/google-research/master/mbpp/sanitized-mbpp.json"
        Out = "sanitized-mbpp.json"
    },
    @{
        Url = "https://raw.githubusercontent.com/google-research/google-research/master/mbpp/README.md"
        Out = "mbpp_README.md"
    }
)

foreach ($download in $downloads) {
    $outPath = Join-Path $raw $download.Out
    Invoke-WebRequest -Uri $download.Url -OutFile $outPath -UseBasicParsing
}

$archives = @(
    "exercism_problem_specifications_main.zip",
    "exercism_python_main.zip",
    "exercism_cpp_main.zip"
)

foreach ($archive in $archives) {
    $zip = Join-Path $raw $archive
    $dest = Join-Path $extracted ([IO.Path]::GetFileNameWithoutExtension($archive))
    if (Test-Path $dest) {
        Remove-Item -LiteralPath $dest -Recurse -Force
    }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Expand-Archive -LiteralPath $zip -DestinationPath $dest -Force
}

Get-ChildItem $raw | Select-Object Name, Length
