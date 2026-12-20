---
title: Congestion Control
toc: true
weight: 10
---

Congestion control limits how fast an endpoint sends data to avoid overloading the network. The client and server independently choose the congestion control algorithm they use for sending.

## NewReno

By default, quic-go uses a NewReno-based congestion controller following [Section 7 of RFC 9002](https://datatracker.ietf.org/doc/html/rfc9002#section-7), with a few modifications. It uses hybrid slow start (HyStart) and a larger initial congestion window. It reduces the congestion window less aggressively on packet loss and undoes reductions caused by spurious loss detection. It doesn't implement persistent congestion detection ([Section 7.6 of RFC 9002](https://datatracker.ietf.org/doc/html/rfc9002#section-7.6)) yet.

## Prague (experimental)

[Prague](https://datatracker.ietf.org/doc/draft-briscoe-iccrg-prague-congestion-control/) is designed to keep queuing delays low on networks that support [L4S](https://datatracker.ietf.org/doc/html/rfc9330). It requires Explicit Congestion Notification (ECN). If the underlying `net.PacketConn` doesn't support ECN, quic-go falls back to NewReno.

{{< callout type="warning" >}}
  Some routers use [Classic ECN in a shared queue](https://datatracker.ietf.org/doc/html/rfc9331#section-4.3.1), treating Prague's ECT(1) packets the same as NewReno's ECT(0) packets. Prague expects more frequent congestion marks, so it can back off too little and take an unfair share of the bandwidth.

  Prague support is experimental because quic-go doesn't yet detect this situation and fall back to NewReno.
{{< /callout >}}

To enable Prague, set the `CongestionControl` field on the sender's `quic.Config`.

```go
quic.Config{
  CongestionControl: quic.CongestionControlPrague,
}
```


## Future Work

* Implement [Careful Resume (RFC 9959)](https://datatracker.ietf.org/doc/html/rfc9959): [#4159](https://github.com/quic-go/quic-go/issues/4159)
* Pluggable Congestion Control: [#776](https://github.com/quic-go/quic-go/issues/776)
* Implement persistent congestion detection: [#1691](https://github.com/quic-go/quic-go/issues/1691)
