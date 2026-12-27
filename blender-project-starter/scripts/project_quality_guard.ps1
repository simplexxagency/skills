$ErrorActionPreference='Stop'
try {
    $d=[Console]::In.ReadToEnd()|ConvertFrom-Json
    $event=[string]$d.hook_event_name
    if ($event -notin @('SessionStart','UserPromptSubmit')) { Write-Output '{}'; exit 0 }
    $root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
    $m=Get-Content -Raw -LiteralPath (Join-Path $root 'Reference/REFERENCE_MANIFEST.json')|ConvertFrom-Json
    $p=Join-Path (Join-Path $root 'Reference') $m.filename
    $ok=(Test-Path -LiteralPath $p -PathType Leaf) -and ((Get-Item -LiteralPath $p).Length -eq [long]$m.bytes) -and ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash -eq $m.sha256) -and ($m.status -eq 'packed and sha256 verified')
    $check=if($ok){'External reference integrity PASS.'}else{'REFERENCE INTEGRITY FAILED: stop and repair reference before modeling.'}
    $context=$check+' Read AGENTS.md and ASTRA_PROMPT.md. Match original reference; no unapproved simplification. Inspect viewport/geometry, seams, UV/materials and packed assets. Follow RENDER_BUDGET.md: minimal necessary diagnostic stills only, no unsolicited media or animation renders.'
    @{hookSpecificOutput=@{hookEventName=$event;additionalContext=$context}}|ConvertTo-Json -Depth 4 -Compress
} catch {
    @{hookSpecificOutput=@{hookEventName=$event;additionalContext='Starter reference check could not be completed. Stop and verify original reference manually before modeling.'}}|ConvertTo-Json -Depth 4 -Compress
}
