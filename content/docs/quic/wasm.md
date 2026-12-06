---
title: WASM
toc: true
weight: 99
---

It is possible to compile an application using quic-go to WASM (`GOOS=wasip1` and `GOOS=js`).

## UDP Sockets

The Go standard library doesn't provide UDP sockets on WASM. Instead, the `net` package uses an in-process fake network. This means that `quic.ListenAddr` and `quic.DialAddr` don't return an error, but packets never leave the process.

The application needs to create the UDP socket using the socket API of the WASM runtime, and pass it to a [`quic.Transport`]({{< relref path="transport.md" >}}):

```go
var udpConn net.PacketConn // created using the runtime's socket API

tr := &quic.Transport{Conn: udpConn}
ln, err := tr.Listen(<tls.Config>, <quic.Config>)
// or, when dialing:
conn, err := tr.Dial(ctx, <server address>, <tls.Config>, <quic.Config>)
```

The `wasip1` API [lacks support](https://go.dev/blog/wasi) for UDP sockets, so this requires a runtime-specific extension, for example:

* [wasinet](https://github.com/egdaemon/wasinet) creates UDP sockets using host functions, which the application embedding [wazero](https://wazero.io) registers.
* The [WASIX fork of the Go toolchain](https://github.com/wasix-org/go) implements the `net` package using [Wasmer](https://wasmer.io)'s WASIX sockets. With this toolchain, `quic.ListenAddr` and `quic.DialAddr` work as usual. Note that the fork might not support the Go versions required by quic-go.

These are third-party projects, and quic-go is not tested with them.

WASI 0.2 and 0.3 define a socket API, but Go doesn't support them (see [golang/go#77141](https://github.com/golang/go/issues/77141)).

In the browser (`GOOS=js`), the [Direct Sockets API](https://wicg.github.io/direct-sockets/) provides UDP sockets, but only to Isolated Web Apps in Chrome.


## Limitations

On WASM, quic-go can't use [optimizations]({{< relref path="optimizations.md" >}}) like GSO and ECN. Since it can't set the DF bit, Path MTU Discovery is disabled as well.
