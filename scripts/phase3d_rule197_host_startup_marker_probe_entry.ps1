[byte[]]$marker = @(
    77, 82, 73, 69, 95, 82, 85, 76, 69, 49, 57, 55, 95, 83, 67, 82, 73,
    80, 84, 95, 66, 79, 68, 89, 95, 69, 78, 84, 69, 82, 69, 68, 10
)
$stream = [System.Console]::OpenStandardOutput()
$stream.Write($marker, 0, $marker.Length)
$stream.Flush()
exit 0
