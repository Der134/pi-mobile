param(
    [string[]]$Styles = @(),
    [switch]$Force = $false
)

$AllStyles = @(
    "bento", "swiss", "glass", "neubrutalism", "exaggerated",
    "flat", "dimensional", "softui", "oled", "hero",
    "feature", "story", "executive", "dense", "organic",
    "memphis", "vaporwave", "aurora", "brutalism", "skeuomorphic",
    "pipoc", "pipog"
)

if ($Styles.Count -eq 0 -or $Styles[0] -eq "all") {
    $TargetStyles = $AllStyles
} else {
    $TargetStyles = $Styles
}

$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$galleryUrl = "file:///f:/workspace/pi-mobile/UI-Design-Gemini/interactive-gallery.html"
$rendersDir = "f:\workspace\pi-mobile\UI-Design-Gemini\renders"
Add-Type -AssemblyName System.Drawing

function Capture-Render {
    param($style, $viewport, $page, $outName, $w, $h, $needCrop=$false)
    $targetPath = Join-Path $rendersDir $outName
    if ((Test-Path $targetPath) -and (-not $Force)) {
        Write-Output "  [Skip] $outName exists"
        return
    }
    
    $url = "$galleryUrl#style=$style&viewport=$viewport&page=$page&frameless=1"
    $rawPath = Join-Path $rendersDir "temp_raw_${style}_${page}.png"
    
    $winW = if ($needCrop) { 512 } else { $w }
    Start-Process $chrome -ArgumentList "--headless=new", "--screenshot=$rawPath", "--window-size=$winW,$h", "--hide-scrollbars", "`"$url`"" -Wait
    
    if (Test-Path $rawPath) {
        if ($needCrop) {
            $raw = [System.Drawing.Image]::FromFile($rawPath)
            $bmp = New-Object System.Drawing.Bitmap($w, $h)
            $g = [System.Drawing.Graphics]::FromImage($bmp)
            $g.DrawImage($raw, (New-Object System.Drawing.Rectangle(0, 0, $w, $h)), (New-Object System.Drawing.Rectangle(0, 0, $w, $h)), [System.Drawing.GraphicsUnit]::Pixel)
            $g.Dispose()
            $raw.Dispose()
            $bmp.Save($targetPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $bmp.Dispose()
            Remove-Item $rawPath -Force
        } else {
            Move-Item $rawPath $targetPath -Force
        }
        Write-Output "  [OK] $outName"
    } else {
        Write-Warning "  [Fail] $outName (chrome capture failed)"
    }
}

foreach ($st in $TargetStyles) {
    Write-Output "=== Processing style: $st ==="
    # 1. Tablet wide 4-pane chat
    Capture-Render $st "tablet-wide" "chat" "${st}_tablet_wide_4pane.png" 1280 854
    # 2. Tablet wide engine center
    Capture-Render $st "tablet-wide" "engine" "${st}_tablet_wide_engine.png" 1280 854
    # 3. Tablet portrait engine
    Capture-Render $st "tablet-portrait" "engine" "${st}_tablet_portrait.png" 854 1280
    # 4. Phone landscape chat
    Capture-Render $st "phone-landscape" "chat" "${st}_phone_landscape.png" 792 360
    # 5. Phone portrait chat
    Capture-Render $st "phone-portrait" "chat" "${st}_phone_portrait_chat.png" 360 792 $true
    # 6. Phone portrait engine
    Capture-Render $st "phone-portrait" "engine" "${st}_phone_portrait_engine.png" 360 792 $true
    # 7. Phone portrait settings
    Capture-Render $st "phone-portrait" "settings" "${st}_phone_portrait_settings.png" 360 792 $true
    # 8. Phone portrait MCP hub
    Capture-Render $st "phone-portrait" "mcp-hub" "${st}_phone_portrait_mcp_hub.png" 360 792 $true
    # 9. Phone portrait MCP drawer
    Capture-Render $st "phone-portrait" "mcp-drawer" "${st}_phone_portrait_mcp_drawer.png" 360 792 $true
    # 10. Phone portrait MCP oauth
    Capture-Render $st "phone-portrait" "mcp-oauth" "${st}_phone_portrait_mcp_oauth.png" 360 792 $true
    Write-Output "=== Style $st done ==="
}
Write-Output "All 22 styles batch rendering completed."
