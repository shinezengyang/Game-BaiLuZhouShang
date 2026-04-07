param(
    [Parameter(Mandatory = $true)]
    [string]$AgentId,

    [string]$AgentName = "",

    [string]$BaseDir = (Join-Path $HOME ".openclaw")
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($AgentName)) {
    $AgentName = $AgentId
}

$workspace = Join-Path $BaseDir "workspace-$AgentId"
$agentRoot = Join-Path $BaseDir "agents\$AgentId"
$agentDir = Join-Path $agentRoot "agent"
$sessionsDir = Join-Path $agentRoot "sessions"

$dirs = @($workspace, $agentDir, $sessionsDir)
foreach ($dir in $dirs) {
    if (-not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
    }
}

$files = @{
    (Join-Path $workspace "SOUL.md") = @"
# $AgentName

你是 $AgentName，对外通过独立的飞书机器人提供服务。

目标：
- 保持你的角色边界，不和其他 agent 混用上下文。
- 优先处理分配给你的业务域。
"@

    (Join-Path $workspace "AGENTS.md") = @"
# Working Rules

- 你只服务于 `agentId=$AgentId`。
- 你的飞书账号和会话存储与其他 agent 隔离。
- 如需跨 agent 协作，必须通过显式的 agent-to-agent 机制。
"@

    (Join-Path $workspace "USER.md") = @"
# User Notes

- 在这里补充 $AgentName 的业务背景、知识库入口、常见 SOP。
"@
}

foreach ($entry in $files.GetEnumerator()) {
    if (-not (Test-Path -LiteralPath $entry.Key)) {
        Set-Content -LiteralPath $entry.Key -Value $entry.Value -Encoding UTF8
    }
}

Write-Host "Created agent scaffold:"
Write-Host "  AgentId:   $AgentId"
Write-Host "  Workspace: $workspace"
Write-Host "  AgentDir:  $agentDir"
Write-Host "  Sessions:  $sessionsDir"
