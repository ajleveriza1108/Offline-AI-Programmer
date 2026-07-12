param(
    [string]$ProjectRoot = "D:\Dropbox\Python\Projects\Uncensored-Local-Programming",
    [switch]$Full
)

$projectValidator = Join-Path $ProjectRoot "Skills\Developer Assistant\Test\validate_phase8.py"
$packageValidator = Join-Path $PSScriptRoot "Skills\Developer Assistant\Test\validate_phase8.py"

if (Test-Path $projectValidator) {
    $validator = $projectValidator
}
elseif (Test-Path $packageValidator) {
    $validator = $packageValidator
}
else {
    throw "validate_phase8.py was not found."
}

$argsList = @($validator)
if ($Full) {
    $argsList += "--full"
}

python @argsList
exit $LASTEXITCODE
