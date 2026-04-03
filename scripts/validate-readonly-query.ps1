# validate-readonly-query.ps1
# PreToolUse hook: blocks SQL write operations, allows SELECT queries only.
# Claude Code passes hook input as JSON via stdin.
# Exit code 2 = block the operation and feed error back to Claude.

$input = $input | ConvertFrom-Json -ErrorAction SilentlyContinue
if (-not $input) {
    $raw = [Console]::In.ReadToEnd()
    $input = $raw | ConvertFrom-Json -ErrorAction SilentlyContinue
}

if (-not $input) { exit 0 }

$command = $input.tool_input.command

if (-not $command) { exit 0 }

# Block SQL write operations (case-insensitive)
if ($command -match '\b(INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|TRUNCATE|REPLACE|MERGE)\b') {
    [Console]::Error.WriteLine("BLOCKED: Write operations not allowed. All database access is READ-ONLY (SELECT only).")
    exit 2
}

exit 0
