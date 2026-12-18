<#
.SYNOPSIS
PowerShell runner for standalone skill repository dvo-docker-compose-local-parity.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dvo-docker-compose-local-parity'
)

$ErrorActionPreference = 'Stop'
$SkillId = '127'
$SkillSlug = 'dvo-docker-compose-local-parity'
$RepoUrl = 'https://github.com/vbc-official/dvo-docker-compose-local-parity.git'

$RequiredInputs = @(
    @{ Field = 'Service Inventory'; Detail = 'List of application containers, databases, caches, queues, and reverse proxies.' },
    @{ Field = 'Startup & Readiness Probes'; Detail = 'Healthcheck commands, ports, intervals, and startup grace periods per service.' },
    @{ Field = 'Environment Configuration'; Detail = 'Non-secret defaults in .env.example and local secret injection strategy.' },
    @{ Field = 'Persistence Requirements'; Detail = 'Directories requiring named volumes, seed scripts, or migration init containers.' }
)
$Checklist = @(
    'Production-parity compose.yaml with healthchecks and isolated networks',
    'Optional compose.override.yaml or profiles for local hot-reload',
    'Documented .env.example with safe local defaults',
    'Verified cold-start test with docker compose down -v && docker compose up -d'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Production-Parity Docker Compose Environments and Healthchecks'
            Category = 'Cloud, DevOps & Platform'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
