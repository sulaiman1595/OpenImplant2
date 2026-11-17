# Phase 7: is a run that is still going stopped when the page's server ends?
# Starts the page (port 8771), starts a long run through it, ENDS the server's first process (as the Task Manager
# would; this is the hard case: the server gets no chance to tidy up), and lists the python processes before and after.
# What it does not do: click the X of the window (not possible from a script here); a closed window ends the same
# server process, so the same mechanism applies (webui.tie_runs_to_this_process).
# usage (from the repository root): powershell -File validation\phase7\stop_server.ps1
$runs = Join-Path $env:TEMP "openimplant_stoptest"
$p = Start-Process -FilePath ".venv\Scripts\python.exe" -ArgumentList "-m","openimplant","ui","--no-browser","--port","8771","--runs",$runs -PassThru
Start-Sleep -Seconds 4
$page = (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8771/").Content
$token = [regex]::Match($page, 'const TOKEN = "([^"]+)"').Groups[1].Value
$body = '{"ion":"As","kev":"100","dose":"1e15","depth":"5000","ions":"4000000","steps":"400"}'
$r = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8771/api/run" -Headers @{"X-Token"=$token} -ContentType "application/json" -Body $body
"run started: " + $r.name
Start-Sleep -Seconds 10
$mine = { @(Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like '*8771*' -or $_.CommandLine -like '*openimplant_stoptest*' }) }
$before = & $mine
"python processes of this test while the run is going: " + $before.Count
$before | ForEach-Object { "   pid " + $_.ProcessId + " parent " + $_.ParentProcessId + "  " + $_.CommandLine.Substring($_.CommandLine.IndexOf('-m openimplant'), [Math]::Min(40, $_.CommandLine.Length - $_.CommandLine.IndexOf('-m openimplant'))) }
Stop-Process -Id $p.Id -Force
Start-Sleep -Seconds 6
$after = & $mine
"python processes of this test 6 s after the server was ended: " + $after.Count
$after | ForEach-Object { "   LEFT: pid " + $_.ProcessId; Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
"summary.json written: " + (Test-Path (Join-Path (Join-Path $runs $r.name) "summary.json"))
if ($after.Count -eq 0) { "-> PASS" } else { "-> FAIL" }
