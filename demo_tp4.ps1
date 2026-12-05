# Demonstration TP4 - DVC devant le professeur
# Lancement : powershell -ExecutionPolicy Bypass -File demo_tp4.ps1
# Option    : -SansPause pour tout derouler sans attendre Entree
param([switch]$SansPause)

Set-Location $PSScriptRoot
$env:PATH = "$PSScriptRoot\.venv\Scripts;$env:PATH"
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Titre($texte) {
    Write-Host ''
    Write-Host ('=' * 70) -ForegroundColor Cyan
    Write-Host "  $texte" -ForegroundColor Cyan
    Write-Host ('=' * 70) -ForegroundColor Cyan
}
function Cmd($ligne) {
    Write-Host "PS> $ligne" -ForegroundColor Yellow
    Invoke-Expression $ligne
}
function Pause {
    if (-not $SansPause) { Read-Host "`n[Entree pour continuer]" | Out-Null }
}

# OneDrive pose l'attribut lecture seule sur .dvc\tmp (fait echouer dvc exp)
attrib -R .dvc\tmp /S /D | Out-Null

Titre '0. Etat du depot : commits, tags, stockage distant'
Cmd 'git log --oneline -6'
Cmd 'git tag'
Cmd 'dvc remote list'
Pause

Titre '1. Le pointeur .dvc : Git ne versionne que ce petit fichier'
Cmd 'Get-Content data/transactions.csv.dvc'
Cmd '"{0} octets pour le pointeur" -f (Get-Item data/transactions.csv.dvc).Length'
Cmd '"{0} octets pour les donnees" -f (Get-Item data/transactions.csv).Length'
Cmd 'Get-Content data/.gitignore'
Pause

Titre '2. Retour arriere complet : git checkout + dvc checkout'
Cmd 'git checkout -q v1; dvc checkout'
Cmd 'Get-Content data/transactions.csv -TotalCount 2'
Cmd 'git checkout -q master; dvc checkout'
Cmd 'Get-Content data/transactions.csv -TotalCount 2'
Write-Host '  -> 493.42 x 1.3 = 641.45 : code et donnees coherents' -ForegroundColor Green
Pause

Titre '3. Le pipeline : dvc.yaml et graphe des dependances'
Cmd 'Get-Content dvc.yaml'
Cmd 'dvc dag'
Pause

Titre '4. Le cache : rien n a change, rien n est rejoue'
Cmd 'dvc repro'
Pause

Titre '5. Declenchement cible : on ne change que max_depth (6 -> 8)'
Cmd "(Get-Content params.yaml) -replace 'max_depth: 6', 'max_depth: 8' | Set-Content params.yaml"
Cmd 'dvc params diff'
# --no-run-cache : max_depth=8 a deja ete calcule par dvc exp, on force le vrai calcul
Cmd 'dvc repro --no-run-cache'
Cmd 'dvc metrics diff HEAD'
Write-Host '  -> preparer saute, seuls entrainer et evaluer sont rejoues' -ForegroundColor Green
# remise en etat : on revient au commit, le modele est restaure depuis le cache
git checkout -q -- params.yaml dvc.lock reports/metrics.json reports/confusion.png
dvc checkout -q
Pause

Titre '6. Comparaison des experimentations (aucun commit cree)'
# les experiences sont rattachees au commit 923a796 : -n 3 affiche les 3 derniers commits
Cmd "dvc exp show -n 3 --only-changed --drop 'Created|State|Executor|model.pkl' --no-pager"
Cmd 'git log --oneline -3'
Pause

Titre '7. Travail en equipe : un collegue clone puis dvc pull'
$projet = (Get-Location).Path
$collegue = Join-Path $env:TEMP 'collegue'
if (Test-Path $collegue) { Remove-Item -Recurse -Force $collegue }
Cmd "git clone -q `"$projet`" `"$collegue`""
Push-Location $collegue
Cmd 'Get-ChildItem data -Name'
Cmd 'dvc pull'
Cmd '(Get-FileHash data/transactions.csv -Algorithm MD5).Hash'
Pop-Location
Cmd '(Get-FileHash data/transactions.csv -Algorithm MD5).Hash'
Write-Host '  -> meme empreinte md5 chez le collegue et chez nous' -ForegroundColor Green

Titre 'Fin de la demonstration'
Cmd 'dvc status'
