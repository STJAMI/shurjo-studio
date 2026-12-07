<#
.SYNOPSIS
  Install, upgrade, or uninstall all 18 Shurjo Studio static TrueType fonts for the current Windows user (no admin required).
  Handles locked in-use older versions gracefully by writing versioned filenames and updating HKCU font registrations.

.EXAMPLE
  .\scripts\install_windows.ps1
  .\scripts\install_windows.ps1 -Uninstall
#>
param(
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'

$RepoRoot = Split-Path -Parent $PSScriptRoot
$FontSourceDir = Join-Path $RepoRoot 'fonts\ttf'
$UserFontsDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$RegPath = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
$VersionTag = 'v1.2'

$FontRegistryMap = [ordered]@{
    'ShurjoStudio-Thin.ttf'               = 'Shurjo Studio Thin (TrueType)'
    'ShurjoStudio-ExtraLight.ttf'         = 'Shurjo Studio ExtraLight (TrueType)'
    'ShurjoStudio-Light.ttf'              = 'Shurjo Studio Light (TrueType)'
    'ShurjoStudio-Regular.ttf'            = 'Shurjo Studio Regular (TrueType)'
    'ShurjoStudio-Medium.ttf'             = 'Shurjo Studio Medium (TrueType)'
    'ShurjoStudio-SemiBold.ttf'           = 'Shurjo Studio SemiBold (TrueType)'
    'ShurjoStudio-Bold.ttf'               = 'Shurjo Studio Bold (TrueType)'
    'ShurjoStudio-ExtraBold.ttf'          = 'Shurjo Studio ExtraBold (TrueType)'
    'ShurjoStudio-Black.ttf'              = 'Shurjo Studio Black (TrueType)'
    'ShurjoStudio-ThinOblique.ttf'        = 'Shurjo Studio Thin Oblique (TrueType)'
    'ShurjoStudio-ExtraLightOblique.ttf'  = 'Shurjo Studio ExtraLight Oblique (TrueType)'
    'ShurjoStudio-LightOblique.ttf'       = 'Shurjo Studio Light Oblique (TrueType)'
    'ShurjoStudio-Oblique.ttf'            = 'Shurjo Studio Oblique (TrueType)'
    'ShurjoStudio-MediumOblique.ttf'      = 'Shurjo Studio Medium Oblique (TrueType)'
    'ShurjoStudio-SemiBoldOblique.ttf'    = 'Shurjo Studio SemiBold Oblique (TrueType)'
    'ShurjoStudio-BoldOblique.ttf'        = 'Shurjo Studio Bold Oblique (TrueType)'
    'ShurjoStudio-ExtraBoldOblique.ttf'   = 'Shurjo Studio ExtraBold Oblique (TrueType)'
    'ShurjoStudio-BlackOblique.ttf'       = 'Shurjo Studio Black Oblique (TrueType)'
}

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class FontNative {
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
    public static extern int AddFontResourceW(string lpszFilename);
    [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
    public static extern int RemoveFontResourceW(string lpszFilename);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    public static extern IntPtr SendMessageTimeoutW(IntPtr hWnd, uint Msg, UIntPtr wParam, IntPtr lParam, uint fuFlags, uint uTimeout, out UIntPtr lpdwResult);
}
"@

function Broadcast-FontChange {
    $HWND_BROADCAST = [IntPtr]0xffff
    $WM_FONTCHANGE = [uint32]0x001D
    $SMTO_ABORTIFHUNG = [uint32]0x0002
    $res = [UIntPtr]::Zero
    [void][FontNative]::SendMessageTimeoutW($HWND_BROADCAST, $WM_FONTCHANGE, [UIntPtr]::Zero, [IntPtr]::Zero, $SMTO_ABORTIFHUNG, 1000, [ref]$res)
}

if (-not (Test-Path $RegPath)) {
    New-Item -Path $RegPath -Force | Out-Null
}

if ($Uninstall) {
    $removed = 0
    $regProps = Get-ItemProperty -Path $RegPath -ErrorAction SilentlyContinue
    foreach ($entry in $FontRegistryMap.GetEnumerator()) {
        $regVal = if ($regProps) { $regProps.PSObject.Properties[$entry.Value].Value } else { $null }
        if ($regVal -and (Test-Path $regVal)) {
            [void][FontNative]::RemoveFontResourceW($regVal)
            Remove-Item -LiteralPath $regVal -Force -ErrorAction SilentlyContinue
            $removed++
        }
        Remove-ItemProperty -Path $RegPath -Name $entry.Value -ErrorAction SilentlyContinue
    }
    if (Test-Path $UserFontsDir) {
        Get-ChildItem -Path $UserFontsDir -Filter 'ShurjoStudio-*.ttf' -ErrorAction SilentlyContinue | ForEach-Object {
            [void][FontNative]::RemoveFontResourceW($_.FullName)
            Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
        }
    }
    Broadcast-FontChange
    Write-Output "Uninstalled Shurjo Studio fonts from $UserFontsDir ($removed registry targets removed)."
    exit 0
}

if (-not (Test-Path $UserFontsDir)) {
    New-Item -ItemType Directory -Path $UserFontsDir -Force | Out-Null
}

$installed = 0
$sideBySide = 0
$regProps = Get-ItemProperty -Path $RegPath -ErrorAction SilentlyContinue

foreach ($entry in $FontRegistryMap.GetEnumerator()) {
    $src = Join-Path $FontSourceDir $entry.Key
    if (-not (Test-Path $src)) {
        throw "Missing source font file: $src"
    }

    # Unload any previously registered file for this style first
    $prevPath = if ($regProps -and $regProps.PSObject.Properties[$entry.Value]) { $regProps.PSObject.Properties[$entry.Value].Value } else { $null }
    if ($prevPath -and (Test-Path $prevPath)) {
        [void][FontNative]::RemoveFontResourceW($prevPath)
    }

    $dst = Join-Path $UserFontsDir $entry.Key
    if (Test-Path $dst) {
        [void][FontNative]::RemoveFontResourceW($dst)
    }

    try {
        Copy-Item -LiteralPath $src -Destination $dst -Force -ErrorAction Stop
    } catch [System.IO.IOException] {
        # Existing file is locked by Windows Font Cache -> install to versioned filename & repoint registry
        $stem = [System.IO.Path]::GetFileNameWithoutExtension($entry.Key)
        $dst = Join-Path $UserFontsDir "${stem}_${VersionTag}.ttf"
        if (Test-Path $dst) {
            [void][FontNative]::RemoveFontResourceW($dst)
        }
        Copy-Item -LiteralPath $src -Destination $dst -Force -ErrorAction Stop
        $sideBySide++
    }

    New-ItemProperty -Path $RegPath -Name $entry.Value -Value $dst -PropertyType String -Force | Out-Null
    [void][FontNative]::AddFontResourceW($dst)
    $installed++
}

Broadcast-FontChange
Write-Output "Installed $installed Shurjo Studio $VersionTag fonts for current user ($env:USERNAME) in $UserFontsDir ($sideBySide upgraded via versioned filename due to Font Cache lock)."
