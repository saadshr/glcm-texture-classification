param(
    [string]$Pptx = (Join-Path $PSScriptRoot 'presentation_glcm_ensam_finale.pptx')
)

$ErrorActionPreference = 'Stop'
$resolvedDeck = (Resolve-Path -LiteralPath $Pptx).Path
if ((Split-Path -Parent $resolvedDeck) -ne $PSScriptRoot) {
    throw 'Utiliser une copie de livraison dans le dossier de présentation.'
}
$renderFolder = Join-Path $PSScriptRoot 'apercus'
New-Item -ItemType Directory -Path $renderFolder -Force | Out-Null
$pdfPath = Join-Path $PSScriptRoot 'presentation_glcm_ensam_finale.pdf'
$powerPointWasRunning = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = $null
$deck = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    # Ouvrir sans fenêtre et en lecture seule ; ne jamais sauvegarder le PPTX source.
    $deck = $app.Presentations.Open($resolvedDeck, -1, 0, 0)
    if ($deck.Slides.Count -ne 18) { throw "Nombre inattendu : $($deck.Slides.Count)" }
    $findings = @()
    $slideSummary = @()
    foreach ($slide in $deck.Slides) {
        $pngPath = Join-Path $renderFolder ('{0:D2}_diapositive.png' -f $slide.SlideIndex)
        $slide.Export($pngPath, 'PNG', 2560, 1440)
        $textShapeCount = 0
        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
                $textShapeCount++
                if ($shape.TextFrame2.TextRange.BoundHeight -gt ($shape.Height + 3)) {
                    $findings += [pscustomobject]@{ slide = $slide.SlideIndex; type = 'hauteur_texte_a_inspecter'; shape = $shape.Name; text = $shape.TextFrame.TextRange.Text }
                }
            }
            if ($shape.Left -lt -2 -or $shape.Top -lt -2 -or
                $shape.Left + $shape.Width -gt $deck.PageSetup.SlideWidth + 2 -or
                $shape.Top + $shape.Height -gt $deck.PageSetup.SlideHeight + 2) {
                $findings += [pscustomobject]@{ slide = $slide.SlideIndex; type = 'hors_canevas_a_inspecter'; shape = $shape.Name }
            }
        }
        $slideSummary += [pscustomobject]@{ slide = $slide.SlideIndex; shapes = $slide.Shapes.Count; editable_text_shapes = $textShapeCount; png = (Split-Path -Leaf $pngPath) }
    }
    $deck.SaveAs($pdfPath, 32)
    [pscustomobject]@{
        engine = 'Microsoft PowerPoint COM'; slides = $deck.Slides.Count
        render_size = @(2560,1440); pdf = (Split-Path -Leaf $pdfPath)
        pptx_opened_read_only = $true; source_pptx_saved = $false
        slide_summary = $slideSummary; findings_for_visual_review = $findings
    } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'validation/powerpoint.json') -Encoding utf8
    Write-Output "Export terminé : 18 PNG 2560×1440 et PDF ; $($findings.Count) alertes géométriques à inspecter."
}
finally {
    if ($null -ne $deck) { $deck.Close() }
    if ($null -ne $app -and !$powerPointWasRunning) { $app.Quit() }
    if ($null -ne $deck) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($deck) }
    if ($null -ne $app) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app) }
}
