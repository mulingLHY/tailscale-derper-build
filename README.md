# Tailscale DERP patched builder

This repository builds the upstream `tailscale.com/cmd/derper` binary for
`linux/amd64` with CGO disabled, applying one deliberately narrow source patch.

## What is changed

In `cmd/derper/cert.go`, the workflow removes only the ClientHello SNI equality
check in `manualCertManager.getCertificate()`:

```go
if hi.ServerName != m.hostname && !m.noHostname {
    return nil, fmt.Errorf("cert mismatch with hostname: %q", hi.ServerName)
}
```

This allows the manual certificate provider to return its configured certificate
regardless of the SNI hostname presented by the TLS client.

**What is not changed:** `NewManualCertManager()` still calls
`x509Cert.VerifyHostname(hostname)`. The certificate must still be valid for
the configured `-hostname`. No client-side certificate verification is disabled
or modified by this build.

Removing the server-side SNI gate does not make clients trust an arbitrary
self-signed certificate. Configure the DERP map/client trust identity correctly
(for example, the supported certificate fingerprint mechanism) and protect the
private key.

## Build

1. Open **Actions → Build patched Tailscale DERP**.
2. Select **Run workflow**.
3. Choose an upstream Tailscale tag, branch, or commit (default: `v1.106.4`).
4. Download the `derper-linux-amd64-...` artifact from the completed run.

The artifact contains:
- `derper`: Linux x86_64 executable
- `SHA256SUMS`: SHA-256 checksum
- `BUILD-INFO.txt`: upstream ref/commit, Go version, target, and patch description

The Go toolchain is selected from the checked-out upstream `go.mod`. The workflow
does not deploy to a server and requires no repository secrets.

## Reproducibility and review

The workflow prints the exact upstream commit, Go version, and source diff in its
logs. The patch script fails closed if the expected SNI block is absent or appears
more than once, or if the SAN hostname validation check is not present exactly
once. Review the source diff and build metadata for each run before deploying.
