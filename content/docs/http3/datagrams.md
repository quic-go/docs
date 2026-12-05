---
title: HTTP Datagrams
toc: true
weight: 10
---

[RFC 9297](https://datatracker.ietf.org/doc/rfc9297/) defines how QUIC datagrams (as defined in [RFC 9221](https://datatracker.ietf.org/doc/rfc9221/)) can be used in HTTP.

All HTTP Datagrams are associated with an HTTP request. Datagrams can only be sent with HTTP request methods that explicitly support them. For example, the GET and POST methods can't be used for HTTP Datagrams.

## On the Server Side

Since HTTP Datagram support is an HTTP/3 extension, it needs to be negotiated using the [HTTP/3 SETTINGS]({{< relref "server.md#settings" >}}) before it can be used. Since SETTINGS are sent in a unidirectional stream, it is not guaranteed that the SETTINGS are available as soon as the QUIC handshake completes.

For example, if a client sends a request immediately after the handshake completes and the QUIC packet containing the SETTINGS is lost, the SETTINGS will not be available until a retransmission is received.

To use HTTP datagrams, the server must set `http3.Server.EnableDatagrams` and check that the peer enabled support.

```go
http.HandleFunc("/datagrams", func(w http.ResponseWriter, r *http.Request) {
	conn := w.(http3.Settingser)
	// wait for the client's SETTINGS
	select {
	case <-conn.ReceivedSettings():
	case <-time.After(10 * time.Second):
		// didn't receive SETTINGS within 10 seconds
		w.WriteHeader(http.StatusBadRequest)
		return
	}
	// check that HTTP Datagram support is enabled
	settings := conn.Settings()
	if !settings.EnableDatagrams {
		w.WriteHeader(http.StatusBadRequest)
		return
	}
	// HTTP datagrams are available
	w.WriteHeader(http.StatusOK)
	// ... handle the request ...
})
```

After HTTP datagram support has been verified, it is possible to "take over" the stream by type-asserting the `http.ResponseWriter` to an `http3.HTTPStreamer` and calling the `HTTPStream` method. The returned `http3.Stream` has two methods, `SendDatagram` and `ReceiveDatagram`, to send and receive datagrams, respectively.

`HTTPStream` doesn't send the response header. It is sent by flushing the `http.ResponseWriter`, either before or after calling `HTTPStream`. Writes to the stream fail until the response header has been sent, and must not be made while the `http.ResponseWriter` is being flushed.

Once `HTTPStream` has been called, the stream behaves akin to a [QUIC Stream]({{< relref "../quic/streams.md" >}}) in terms of reads, writes and stream cancellations.

The `http3.Stream` still applies HTTP/3 DATA framing to reads and writes. The Capsule protocol defined in [Section 3 of RFC 9297](https://datatracker.ietf.org/doc/html/rfc9297#section-3) sends capsules inside these DATA frames.


Continuing the code sample from above:

```go
http.HandleFunc("/datagrams", func(w http.ResponseWriter, r *http.Request) {
	// ... check for HTTP datagram support, see above
	w.WriteHeader(http.StatusOK)
	// send the response header
	if err := http.NewResponseController(w).Flush(); err != nil {
		// ... handle error ...
	}

	str := w.(http3.HTTPStreamer).HTTPStream()

	// send an HTTP datagram
	err := str.SendDatagram([]byte("foobar"))
	// ... handle error ...

	// receive an HTTP datagram
	data, err := str.ReceiveDatagram(context.Background())
	// ... handle error ...

	// send data in HTTP/3 DATA frames
	str.Write([]byte("message"))
	str.Close()
})
```

## On the Client Side

On the client side, the client needs to use an `http3.ClientConn` from the `http3.Transport`. It is not possible to use HTTP datagrams when using the `Transport`'s `RoundTrip` method.

The `http3.ClientConn` manages a single QUIC connection to a remote server.

The client is required to check that the server enabled HTTP datagram support by checking the SETTINGS:

```go
// ... dial a quic.Conn to the target server
// make sure to enable QUIC datagrams and set the "h3" ALPN
tr := &http3.Transport{
	EnableDatagrams: true,
}
conn := tr.NewClientConn(qconn)
// wait for the server's SETTINGS
select {
case <-conn.ReceivedSettings():
case <-conn.Context().Done():
	// connection closed
	return
}
settings := conn.Settings()
if !settings.EnableDatagrams {
	// no datagram support
	return
}
```

Since an HTTP/3 server can [send SETTINGS]({{< relref "server.md#settings" >}}) in 0.5-RTT data, the SETTINGS are usually available right after completion of the QUIC handshake (barring packet loss, or an unoptimized HTTP/3 server implementation).

```go
str, err := conn.OpenRequestStream(ctx)
// ... handle error ...

// send the HTTP request
err = str.SendRequestHeader(req)
// ... handle error ...
// It now takes (at least) 1 RTT until we receive the server's HTTP response.
// We can start sending HTTP datagrams now.
go func() {
	// send an HTTP datagram
	err := str.SendDatagram([]byte("foobar"))
	// ... handle error ...

	// receive an HTTP datagram
	data, err := str.ReceiveDatagram(context.Background())
	// ... handle error ...
}()

// read the server's HTTP response
rsp, err := str.ReadResponse()
// ... handle error ...
```

The `http3.RequestStream` returned by `OpenRequestStream` splits the sending of the HTTP request and the receiving of the HTTP response into two separate API calls (compare that to the standard library's `RoundTrip` function). The reason is that sending an HTTP request and receiving the HTTP response from the server takes (at least) one network roundtrip. RFC 9297 allows the sending of HTTP datagrams as soon as the request has been sent.
