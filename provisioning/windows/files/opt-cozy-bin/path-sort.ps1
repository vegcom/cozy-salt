# 📜 Path resolution
$existingPaths = [System.Environment]::GetEnvironmentVariable("Path", "Machine") -split ";" | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
$programDirs = @("C:\Program Files", "C:\Program Files (x86)")

# Find every unique directory containing an .exe
$exeDirs = foreach ($dir in $programDirs) {
    if (Test-Path $dir) {
        Get-ChildItem -Path $dir -Filter "*.exe" -Recurse -File -ErrorAction SilentlyContinue | 
            Select-Object -ExpandProperty DirectoryName -Unique
    }
}

# Combine, normalize trailing slashes, sort, and deduplicate
$finalPaths = ($existingPaths + $exeDirs) | 
    ForEach-Object { $_.Trim().TrimEnd('\') } | 
    Where-Object { -not [string]::IsNullOrWhiteSpace($_) } | 
    Sort-Object -Unique

# Join back into a single semicolon-separated string
$newPathString = $finalPaths -join ";"
Write-Host "FIXME: not writing $newPathString"
# [System.Environment]::SetEnvironmentVariable("Path", $newPathString, "Machine")
