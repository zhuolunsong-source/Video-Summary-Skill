param([ValidateSet('auto','cpu','cuda')][string]$Device='auto',[string]$Model='large-v3',[string]$Destination,[string]$PythonPath,[switch]$PortablePython,[string]$IndexUrl='https://pypi.org/simple')
$ErrorActionPreference='Stop'
if(-not $Destination){$Destination=Join-Path (Split-Path $PSScriptRoot -Parent) 'video-reading-configured'}
$Destination=[IO.Path]::GetFullPath($Destination)
foreach($protected in @($env:WINDIR,$env:ProgramFiles,${env:ProgramFiles(x86)})){
 if($protected -and ($Destination -eq $protected -or $Destination.StartsWith($protected.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase))){throw 'Choose an IT-approved writable workspace folder, outside Windows and Program Files.'}
}
if(Test-Path -LiteralPath $Destination){throw "Destination exists: $Destination. Review it before updating."}
if(-not $PortablePython){
 if(-not $PythonPath){$py=Get-Command python -ErrorAction SilentlyContinue;if($py){$PythonPath=$py.Source}}
 if(-not $PythonPath){throw 'No approved Python found. Specify -PythonPath, or use -PortablePython only if your company allows portable Python.'}
 & $PythonPath -c "import sys; assert sys.version_info >= (3,10)"
 if($LASTEXITCODE -ne 0){throw 'Approved Python 3.10+ required. No system installer will be run.'}
}
New-Item -ItemType Directory -Path $Destination -Force | Out-Null
Get-ChildItem -LiteralPath $PSScriptRoot -Force | Where-Object {$_.Name -notin '.venv','models','runtime','state','__pycache__','runtime.json','.git'} | Copy-Item -Destination $Destination -Recurse -Force
if($PortablePython){
 & (Join-Path $Destination 'scripts/portable-python.ps1') -Root $Destination
 if($LASTEXITCODE -ne 0){throw 'Portable runtime setup failed; no system installer was run.'}
 $PythonPath=Join-Path $Destination 'runtime/python/python.exe'
 & $PythonPath (Join-Path $Destination 'scripts/bootstrap.py') --portable --device $Device --model $Model --index-url $IndexUrl
}else{
 & $PythonPath (Join-Path $Destination 'scripts/bootstrap.py') --device $Device --model $Model --index-url $IndexUrl
}
if($LASTEXITCODE -ne 0){throw "Configuration incomplete in $Destination. Retry bootstrap with its local Python."}
Write-Output "Configured only inside $Destination. Add this folder as a Codex skill if permitted."
