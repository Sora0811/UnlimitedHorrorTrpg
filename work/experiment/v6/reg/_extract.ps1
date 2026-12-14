param([string]$Path,[string]$Out)
$c = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
# strip style/script
$c = [regex]::Replace($c,'(?is)<style.*?</style>','')
$c = [regex]::Replace($c,'(?is)<script.*?</script>','')
# split on paragraph tags
$parts = [regex]::Split($c,'(?i)<P[\s>]')
$idx = 0
$lines = New-Object System.Collections.Generic.List[string]
for($i=1;$i -lt $parts.Count;$i++){
  $seg = $parts[$i]
  # remove closing P and any leading attributes junk (attributes already consumed partially: leftover 'class=MsoNormal>' style)
  $seg = [regex]::Replace($seg,'(?is)^[^>]*>','')
  $seg = [regex]::Replace($seg,'(?is)</P>.*$','')
  $seg = [regex]::Replace($seg,'(?is)<br\s*/?>',"`n")
  $seg = [regex]::Replace($seg,'(?is)<[^>]+>','')
  $seg = $seg -replace '&nbsp;',' ' -replace '&amp;','&' -replace '&lt;','<' -replace '&gt;','>' -replace '&quot;','"'
  $seg = ($seg -replace '\s+',' ').Trim()
  if($seg.Length -eq 0){ continue }
  $idx++
  $lines.Add(("p{0}`t{1}" -f $idx,$seg))
}
# anything before first P (body text outside P) - report separately
$lines | Set-Content -LiteralPath $Out -Encoding UTF8
"non-empty paragraphs: $idx"
