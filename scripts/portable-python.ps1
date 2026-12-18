param([Parameter(Mandatory=$true)][string]$Root)
$ErrorActionPreference='Stop'
$Root=[IO.Path]::GetFullPath($Root)
if(-not (Test-Path -LiteralPath (Join-Path $Root 'SKILL.md'))){throw 'Root must be this skill directory.'}
foreach($base in @($env:WINDIR,$env:ProgramFiles,${env:ProgramFiles(x86)})){if($base -and ($Root -eq $base -or $Root.StartsWith($base.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase))){throw 'Protected system directory is not allowed.'}}
$runtime=Join-Path $Root 'runtime/python';$downloads=Join-Path $Root 'state/downloads'
New-Item -ItemType Directory -Path $runtime,$downloads -Force | Out-Null
$archive=Join-Path $downloads 'python-3.12.10-embed-amd64.zip'
# Application-local ZIP, not an EXE/MSI installer. Use only if approved by company IT.
Invoke-WebRequest -UseBasicParsing 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' -OutFile $archive
Expand-Archive -LiteralPath $archive -DestinationPath $runtime -Force
$site=Join-Path $runtime 'Lib/site-packages';New-Item -ItemType Directory -Path $site -Force | Out-Null
$metadata=Invoke-RestMethod 'https://pypi.org/pypi/pip/25.0.1/json'
$wheel=$metadata.urls | Where-Object {$_.filename -eq 'pip-25.0.1-py3-none-any.whl'} | Select-Object -First 1
if(-not $wheel){throw 'pip wheel not found'}
$wheelPath=Join-Path $downloads 'pip.zip';Invoke-WebRequest -UseBasicParsing $wheel.url -OutFile $wheelPath
if((Get-FileHash -LiteralPath $wheelPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $wheel.digests.sha256){throw 'pip checksum mismatch'}
Expand-Archive -LiteralPath $wheelPath -DestinationPath $site -Force
@('python312.zip','.','Lib/site-packages','../../scripts','import site') | Set-Content (Join-Path $runtime 'python312._pth') -Encoding ascii
& (Join-Path $runtime 'python.exe') -c "import sys,pip;print(sys.version);print('Application-local pip',pip.__version__)"
if($LASTEXITCODE -ne 0){throw 'Portable Python not runnable. Ask IT for an approved runtime; do not change system policy.'}
