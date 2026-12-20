---
title: Event Logging using qlog
toc: true
weight: 90
---

quic-go logs a wide range of events defined in [draft-ietf-quic-qlog-quic-events](https://datatracker.ietf.org/doc/draft-ietf-quic-qlog-quic-events/), providing comprehensive insights into the internals of a QUIC connection. quic-go uses the streaming log format using JSON Text Sequences (JSON-SEQ), as defined in [draft-ietf-quic-qlog-main-schema](https://www.ietf.org/archive/id/draft-ietf-quic-qlog-main-schema-15.html#section-11.2).

Unfortunately, the original [qvis](https://github.com/quiclog/qvis) has seen little maintenance in recent years. It only supports qlog up to version 0.3, defined in a [2021 draft](https://datatracker.ietf.org/doc/html/draft-ietf-quic-qlog-main-schema-01), so it can't open the `.sqlog` files quic-go writes today.

We recommend [qvis-react](https://qvis-react.vercel.app/), a [React rewrite of qvis](https://github.com/mjoras/qvis-react) that supports the current qlog format.

## Events associated with a Connection

qlog can be activated by setting the `Tracer` callback on the `Config`. It is called as soon as quic-go decides to start the QUIC handshake for a new connection.
`qlog.DefaultConnectionTracer` provides a connection tracer implementation which writes qlog files to a directory specified by the `QLOGDIR` environment variable, if set.
The default qlog tracer can be used like this:
```go
quic.Config{
  Tracer: qlog.DefaultConnectionTracer,
}
```

For more sophisticated use cases, applications can implement the callback:
```go
quic.Config{
  Tracer: func(ctx context.Context, client bool, id quic.ConnectionID) qlogwriter.Trace {
    // application-defined logic
  },
}
```

For incoming connections, the `context.Context` passed to this callback is derived from [`quic.Transport.ConnContext`]({{< relref path="connection.md#conn-context" >}}), and is canceled when the connection closes or the handshake fails. For outgoing connections, it is the context passed to `Dial`.

It is valid to return `nil` for the `qlogwriter.Trace` from this callback. In this case, qlogging will be disabled for this connection.

For example, to log to a file, `qlogwriter.NewConnectionFileSeq` can be used:
```go
quic.Config{
  Tracer: func(ctx context.Context, client bool, id quic.ConnectionID) qlogwriter.Trace {
    // application-defined logic, e.g. to conditionally enable qlogging
    f, err := os.Create(fmt.Sprintf("connection_%s.sqlog", id))
    // ... error handling
    trace := qlogwriter.NewConnectionFileSeq(f, client, id)
    go trace.Run()
    return trace
  },
}
```

## Redacting IP Addresses and Ports

By default, qlog logs IP addresses and ports in the following events:

* `transport:connection_started`
* `transport:parameters_set`

Applications can redact sensitive addresses by wrapping a connection tracer with `qlog.RedactIPs`:

```go
tracer := qlog.RedactIPs(
  qlog.DefaultConnectionTracer,
  func(addr netip.AddrPort, isLocal bool) (string, bool) {
    if isLocal {
      return "***", true
    }
    // Don't redact remote addresses.
    return "", false
  },
)
```

The callback receives the IP address and port, and a flag indicating whether the address belongs to the local endpoint. Returning `true` replaces the IP address with the returned string and omits the port; returning `false` preserves the original values. The example above only redacts local addresses.

## Events not associated with a Connection

When listening for QUIC packets on a UDP socket, there are a couple of events that can happen before an incoming packet can be associated with a QUIC connection. For example, the QUIC packet header might be invalid, forcing us to drop the packet. Or the server might be overloaded and reject a new connection attempt.

qlogging for these events can be enabled by configuring a `Tracer` on the [`Transport`]({{< relref path="transport.md" >}}):
```go
f, err := os.Create("events.sqlog")
// ... error handling
trace := qlogwriter.NewFileSeq(f)
go trace.Run()
quic.Transport{
  Tracer: trace.AddProducer(),
}
```

