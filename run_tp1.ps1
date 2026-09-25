# rejoue l'integralite du TP en une commande
$env:PYTHONUTF8 = "1"
if (Test-Path "D:\Git\cmd") { $env:Path = "D:\Git\cmd;$env:Path" }
python donnees.py # 1. donnees
foreach ($p in '100 4', '200 8', '300 12', '500 16', '600 24') {
    $a = $p -split ' '
    python src/train.py $a[0] $a[1] # 2. serie d'entrainements
}
Write-Host 'TP1 termine - consultez http://127.0.0.1:5000'
