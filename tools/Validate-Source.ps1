[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$Path = (Join-Path (Split-Path -Parent $PSScriptRoot) 'source\original.bin')
)

$ErrorActionPreference = 'Stop'

if (-not ('SpanishTranslation.Crc32' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.IO;

namespace SpanishTranslation {
    public static class Crc32 {
        private static readonly uint[] Table = BuildTable();

        private static uint[] BuildTable() {
            var table = new uint[256];
            for (uint i = 0; i < table.Length; i++) {
                uint value = i;
                for (int bit = 0; bit < 8; bit++) {
                    value = (value & 1) != 0 ? 0xEDB88320u ^ (value >> 1) : value >> 1;
                }
                table[i] = value;
            }
            return table;
        }

        public static string Compute(string path) {
            uint crc = 0xFFFFFFFFu;
            var buffer = new byte[1024 * 1024];
            using (var stream = File.OpenRead(path)) {
                int read;
                while ((read = stream.Read(buffer, 0, buffer.Length)) > 0) {
                    for (int i = 0; i < read; i++) {
                        crc = Table[(crc ^ buffer[i]) & 0xFF] ^ (crc >> 8);
                    }
                }
            }
            return (crc ^ 0xFFFFFFFFu).ToString("X8");
        }
    }
}
'@
}

if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
    throw "Source image not found: $Path"
}

$file = Get-Item -LiteralPath $Path
$md5 = (Get-FileHash -LiteralPath $Path -Algorithm MD5).Hash.ToUpperInvariant()
$sha1 = (Get-FileHash -LiteralPath $Path -Algorithm SHA1).Hash.ToUpperInvariant()
$sha256 = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToUpperInvariant()
$crc32 = [SpanishTranslation.Crc32]::Compute($Path)

$checks = @(
    [pscustomobject]@{ Name = 'Size'; Expected = '129124800'; Actual = [string]$file.Length },
    [pscustomobject]@{ Name = 'CRC32'; Expected = 'AA4F8A5E'; Actual = $crc32 },
    [pscustomobject]@{ Name = 'MD5'; Expected = 'E45F41D921A446D9EEED52C16BBE94E4'; Actual = $md5 },
    [pscustomobject]@{ Name = 'SHA-1'; Expected = 'AF7F343CB4B2F3F5055CEF78A5238D490C63C7DA'; Actual = $sha1 },
    [pscustomobject]@{ Name = 'SHA-256'; Expected = '5CFD55A181FA9A453039487A244C8937F6C348B230C14D9B74EEC5373195A87B'; Actual = $sha256 }
)

$checks | Add-Member -MemberType NoteProperty -Name Match -Value $false -PassThru |
    ForEach-Object { $_.Match = $_.Expected -eq $_.Actual; $_ } |
    Format-Table -AutoSize

if ($checks.Match -contains $false) {
    throw 'Source image does not match the supported SLPM-86651 dump.'
}

Write-Output 'Source image validated: SLPM-86651'
