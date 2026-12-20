# Claude Code SessionStart hook.
# Whatever this prints is added to Claude's context at the start of a session
# (and after a context compaction), so Claude always knows the notes exist.

$root = Join-Path $env:USERPROFILE 'OneDrive\Documents\Claude\notes'
$routing = Join-Path $root 'ROUTING.md'

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if (Test-Path $routing) {
    Write-Output "Session notes live at $root. Project index (ROUTING.md) follows."
    Write-Output "If the user wants to pick up earlier work, use the resume-session skill. Before the user stops, offer end-session."
    Write-Output ""
    Get-Content -Raw -Encoding UTF8 $routing
} else {
    Write-Output "Session notes folder not found at $root."
}
