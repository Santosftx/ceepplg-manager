# Tracker PLG - Protecao das configuracoes
# Uso exclusivo na implantacao autorizada pelo administrador.

$ErrorActionPreference = "Stop"

$pasta = "C:\ProgramData\TrackerPLG"

if (-not (Test-Path $pasta)) {
    New-Item -ItemType Directory -Path $pasta -Force | Out-Null
}

$acl = Get-Acl $pasta

# Desativa a heranca de permissoes.
$acl.SetAccessRuleProtection($true, $false)

# Remove regras existentes.
foreach ($regra in @($acl.Access)) {
    $acl.RemoveAccessRuleSpecific($regra)
}

# Identificadores universais do Windows.
$system = New-Object System.Security.Principal.SecurityIdentifier("S-1-5-18")
$admins = New-Object System.Security.Principal.SecurityIdentifier("S-1-5-32-544")

foreach ($identidade in @($system, $admins)) {
    $regra = New-Object System.Security.AccessControl.FileSystemAccessRule(
        $identidade,
        "FullControl",
        "ContainerInherit,ObjectInherit",
        "None",
        "Allow"
    )

    $acl.AddAccessRule($regra)
}

Set-Acl -Path $pasta -AclObject $acl

# Aplica a protecao tambem aos arquivos e subpastas existentes.
Get-ChildItem -LiteralPath $pasta -Recurse -Force | ForEach-Object {
    $itemAcl = Get-Acl -LiteralPath $_.FullName

    # Remove permissoes herdadas e mantem apenas as regras autorizadas.
    $itemAcl.SetAccessRuleProtection($true, $false)

    foreach ($regraExistente in @($itemAcl.Access)) {
        $itemAcl.RemoveAccessRuleSpecific($regraExistente)
    }

        $heranca = if ($_.PSIsContainer) {
        "ContainerInherit,ObjectInherit"
    } else {
        "None"
    }

    foreach ($identidade in @($system, $admins)) {
        $novaRegra = New-Object System.Security.AccessControl.FileSystemAccessRule(
            $identidade,
            "FullControl",
            $heranca,
            "None",
            "Allow"
        )

        $itemAcl.AddAccessRule($novaRegra)
    }

    Set-Acl -LiteralPath $_.FullName -AclObject $itemAcl
}

Write-Host "Permissoes da pasta e dos arquivos TrackerPLG configuradas."