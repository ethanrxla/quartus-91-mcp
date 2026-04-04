# Windows Setup Notes

## Install requirements
- Quartus Prime installed locally
- Python 3.11+ (recommended)
- Git optional but recommended
- PowerShell

## What to verify manually
### 1. Quartus install location
Common locations:
- `C:\\intelFPGA`
- `C:\\intelFPGA_lite`
- `C:\\altera`

### 2. CLI binaries
Look for things like:
- `quartus_sh.exe`
- `quartus_map.exe`
- `quartus_fit.exe`
- `quartus_sta.exe`

Often under paths like:
- `...\\quartus\\bin64\\`

### 3. Basic command test
In PowerShell, something like:
```powershell
Get-ChildItem C:\intelFPGA* -Directory
```
Then test an executable directly once found.

## Manual info I will likely ask you for
- exact Quartus install path
- edition/version
- target device or board
- where you want project folders to live

## Recommended project root
```text
C:\Users\Ethan\Projects\quartus
```
