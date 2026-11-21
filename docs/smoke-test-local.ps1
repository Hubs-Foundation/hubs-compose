$ports = @(8080, 8989, 4000, 9090, 4443)
Write-Host "=== TCP (porta aberta?) ==="
foreach ($p in $ports) {
  $r = Test-NetConnection -ComputerName 127.0.0.1 -Port $p -WarningAction SilentlyContinue
  "  {0,-6} TcpTestSucceeded={1}" -f $p, $r.TcpTestSucceeded
}

Write-Host ""
Write-Host "=== HTTP (via curl.exe, ignora TLS) ==="
$urls = @(
  'https://hubs.local:8080',
  'https://hubs.local:8989/admin.html',
  'https://hubs.local:4000',
  'https://hubs.local:9090',
  'https://hubs.local:4443'
)
foreach ($u in $urls) {
  $code = & curl.exe -ksS -o NUL -w '%{http_code}' --max-time 10 $u 2>$null
  "  {0,-45} HTTP {1}" -f $u, $code
}
