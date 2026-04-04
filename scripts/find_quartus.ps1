$candidates = @(
    'C:\intelFPGA',
    'C:\intelFPGA_lite',
    'C:\altera'
)

foreach ($base in $candidates) {
    if (Test-Path $base) {
        Get-ChildItem $base -Directory | ForEach-Object {
            $bin64 = Join-Path $_.FullName 'quartus\bin64'
            [PSCustomObject]@{
                Root = $_.FullName
                Bin64 = $bin64
                QuartusSh = (Join-Path $bin64 'quartus_sh.exe')
                Exists = (Test-Path $bin64)
            }
        }
    }
}
