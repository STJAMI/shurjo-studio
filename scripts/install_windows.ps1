<#
.SYNOPSIS
  Install or uninstall all 18 Shurjo Studio static TrueType fonts for the current Windows user (no admin required).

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

# Human-readable Windows registry titles for all 18 static styles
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
    foreach ($entry in $FontRegistryMap.GetEnumerator()) {
        $dst = Join-Path $UserFontsDir $entry.Key
        if (Test-Path $dst) {
            [void][FontNative]::RemoveFontResourceW($dst)
            Remove-Item -LiteralPath $dst -Force -ErrorAction SilentlyContinue
            $removed++
        }
        Remove-ItemProperty -Path $RegPath -Name $entry.Value -ErrorAction SilentlyContinue
    }
    Broadcast-FontChange
    Write-Output "Uninstalled $removed Shurjo Studio font files from $UserFontsDir."
    exit 0
}

if (-not (Test-Path $UserFontsDir)) {
    New-Item -ItemType Directory -Path $UserFontsDir -Force | Out-Null
}

$installed = 0
foreach ($entry in $FontRegistryMap.GetEnumerator()) {
    $src = Join-Path $FontSourceDir $entry.Key
    if (-not (Test-Path $src)) {
        throw "Missing source font file: $src"
    }
    $dst = Join-Path $UserFontsDir $entry.Key
    Copy-Item -LiteralPath $src -Destination $dst -Force
    New-ItemProperty -Path $RegPath -Name $entry.Value -Value $dst -PropertyType String -Force | Out-Null
    [void][FontNative]::AddFontResourceW($dst)
    $installed++
}

Broadcast-FontChange
Write-Output "Installed $installed Shurjo Studio fonts for current user ($env:USERNAME) in $UserFontsDir."
