---
title: QUIC Connection
toc: true
weight: 4
---

The `quic.Conn` is the central object to send and receive application data. Data is not sent directly on the connection, but either on [streams]({{< relref "streams.md" >}}), or (optionally) in so-called [datagrams]({{< relref "datagrams.md" >}}).


## Using the Connection Context {#conn-context}

When a new QUIC connection is established, a number of callbacks might be called during the different stages of the QUIC handshake. Among those are:
* TLS configuration callbacks, e.g. `tls.Config.GetConfigForClient`, `tls.Config.GetCertificate` and `tls.Config.GetClientCertificate`
* QUIC connection tracer configuration (using `quic.Config.Tracer`), used for configuring [qlog event logging]({{< relref "qlog.md" >}}), among others

Applications can identify which QUIC connection these callbacks are called for by attaching values to the context using `Transport.ConnContext` (for incoming connections) and the context passed to `Dial` (for outgoing connections).

For example:
```go
tr := quic.Transport{
  ConnContext: func(ctx context.Context, info *quic.ClientInfo) (context.Context, error) {
    // In practice, generate an identifier that's unique to this one connection,
    // for example by incrementing a counter.
    return context.WithValue(ctx, "foo", "bar"), nil
  },
}

ln, err := tr.Listen(&tls.Config{
  GetConfigForClient: func(info *tls.ClientHelloInfo) (*tls.Config, error) {
    // this context has a key "foo" with value "bar"
    _ = info.Context()
    return <tls.Config>, nil
  },
}, nil)
// ... error handling
conn, err := ln.Accept(context.Background())
// ... error handling

// this context has a key "foo" with value "bar"
_ = conn.Context()
```

The context passed to `ConnContext` is closed once the QUIC connection is closed, or if the handshake fails for any reason.
This allows applications to clean up state that might they might have created in the `ConnContext` callback (e.g. by using `context.AfterFunc`).

{{< callout type="info" >}}
  By returning an error, `ConnContext` can also be used to reject a connection attempt at a very early stage, before the QUIC handshake is started.
  In that case, the connection is closed with a CONNECTION_REFUSED error code.
{{< /callout >}}

## Closing a Connection {#closing}

At any point during the connection, a `quic.Conn` can be closed by calling `CloseWithError`:

```go
conn.CloseWithError(0x42, "I don't want to talk to you anymore 🙉")
```

Error codes are defined by the application and can be any unsigned 62-bit value. The error message is a UTF-8 encoded human-readable reason. The error code allows the receiver to learn why the connection was closed, and the reason can be useful for debugging purposes.
quic-go doesn't provide a way to close a connection without providing an error code or an error message.

{{< callout type="warning" >}}
  This instantly closes the connection. There's no guarantee that any outstanding stream data or datagrams will be delivered.
  In particular, writing to a stream, closing the stream, and immediately closing the connection doesn't guarantee that the peer has received all stream data.

  The application is responsible for ensuring that all data has been delivered before closing the connection.
{{< /callout >}}

Closing the connections makes all calls associated with this connection (accepting and opening streams, reading and writing on streams, sending and receiving datagrams, etc.) return immediately. On the receiver side, the error is surfaced as a `quic.ApplicationError` as soon as it is received.

{{< callout type="warning" >}}
  If the connection is closed before the handshake completes, the error code might not be transmitted to the peer.

  Instead the error might be surfaced as a `quic.TransportError` with an APPLICATION_ERROR error code. This protects from application state being revealed unencrypted on the wire. See [Section 10.2.3 of RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000#section-10.2.3) for details.
{{< /callout >}}


## Idle Timeouts {#idle-timeout}

A QUIC connections can be closed automatically (i.e. without sending of any packets), if it is not used for a certain period of time, the so-called idle timeout. This is especially useful on mobile devices, where waking up the radio just to close a connection would be wasteful.

During the handshake, both client and server advertise the longest time that they want to keep the connection alive when it is idle. Details are specified in [Section 10.1 of RFC 9000](https://datatracker.ietf.org/doc/html/rfc9000#section-10.1). The idle timeout that applies to the connection is the minimum of the two values advertised by the client and by the server, respectively.

The idle timeout can be configured on a per-connection basis using the `MaxIdleTimeout` field on the `quic.Config`:
```go
quic.Config{
  MaxIdleTimeout: 45 * time.Second,
}
```

Internally, every QUIC connection endpoint keeps track of the time when the connection was last used, and silently (without sending any packets) closes the connection if that period exceeds the negotiated idle timeout period.

### Keeping a Connection Alive

Endpoints can prevent the idle timeout from closing a QUIC connection by regularly sending application data. However, an application can also request the QUIC stack to keep the connection alive. This is done by regularly sending a PING frame before the idle timeout expires. A PING frame is a mechanism in QUIC used purely to elicit an acknowledgment from the peer, ensuring the connection is considered active.

Keep-Alives can be configured by setting the `KeepAlivePeriod` option on the `quic.Config`.
```go
quic.Config{
  KeepAlivePeriod: 30 * time.Second,
}
```

This will cause a PING frame to be sent approximately every `KeepAlivePeriod` while the connection is idle. If the idle timeout negotiated between the two endpoints is shorter than the `KeepAlivePeriod`, PING frames may be sent more frequently.

{{< callout type="warning" >}}
  Enabling Keep-Alives doesn't mean that the connection can't experience an idle timeout. For example, the remote node could have crashed, or the path could have become unusable for a number of reasons.
{{< /callout >}}


## Inspecting the Error {#error-assertion}

In case the peer closes the QUIC connection, all calls to open streams, accept streams, as well as all methods on streams immediately return an error. Additionally, it is set as cancellation cause of the connection context. In most cases, applications won't need to closely inspect the error returned. 

All of these errors wrap `net.ErrClosed`, so `errors.Is(err, net.ErrClosed)` can be used to check if the connection was closed. The timeout errors (`quic.HandshakeTimeoutError` and `quic.IdleTimeoutError`) implement `net.Error`, with `Timeout()` returning `true`.

The following example shows how to inspect an error in detail:

```go
if _, ok := errors.AsType[*quic.StatelessResetError](err); ok {
  // stateless reset
} else if _, ok := errors.AsType[*quic.HandshakeTimeoutError](err); ok {
  // connection timed out before completion of the handshake
} else if _, ok := errors.AsType[*quic.IdleTimeoutError](err); ok {
  // idle timeout
} else if appErr, ok := errors.AsType[*quic.ApplicationError](err); ok {
  // application error
  remote := appErr.Remote             // was the error triggered by the peer?
  errorCode := appErr.ErrorCode       // application-defined error code
  errorMessage := appErr.ErrorMessage // application-defined error message
} else if transportErr, ok := errors.AsType[*quic.TransportError](err); ok {
  // transport error
  remote := transportErr.Remote             // was the error triggered by the peer?
  errorCode := transportErr.ErrorCode       // error code (RFC 9000, section 20.1)
  errorMessage := transportErr.ErrorMessage // error message
} else if vnErr, ok := errors.AsType[*quic.VersionNegotiationError](err); ok {
  // version negotiation error
  ourVersions := vnErr.Ours     // locally supported QUIC versions
  theirVersions := vnErr.Theirs // QUIC versions supported by the remote
}
```

* `quic.VersionNegotiationError`: Happens during the handshake, if [Version Negotiation]({{< relref "transport.md#version-negotiation" >}}) fails, i.e. when there is no overlap between the client's and the server's supported QUIC versions.
* `quic.HandshakeTimeoutError`: Happens if the handshake doesn't complete within twice `quic.Config.HandshakeIdleTimeout`, even though packets are still being received from the peer.
* `quic.IdleTimeoutError`: Happens if no packets are received for `quic.Config.HandshakeIdleTimeout` during the handshake (e.g. because the server is unreachable), or after completion of the handshake if the connection is [idle](#idle-timeout) for longer than the minimum of both peers' idle timeouts.
* `quic.StatelessResetError`: Happens when a [Stateless Reset]({{< relref "transport.md#stateless-reset" >}}) is received.
* `quic.TransportError`: Can indicate a QUIC protocol violation, a rejected connection attempt (e.g. `CONNECTION_REFUSED`), or a TLS handshake error.
* `quic.ApplicationError`: Happens when the remote decides to close the connection, see above.

## 📝 Future Work

* Better Configuration of Keep-Alives: [#4382](https://github.com/quic-go/quic-go/issues/4382)
