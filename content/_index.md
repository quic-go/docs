---
title: quic-go
layout: landing
description: >-
  quic-go is an implementation of QUIC (RFC 9000, RFC 9001, RFC 9002) and HTTP/3 (RFC 9114) in pure Go.

hero:
  # The lead sentence opens the page; the template adds a hidden <h1>.
  subtitle: >-
    quic-go is a QUIC and HTTP/3 implementation in pure Go.
    <span class="qg-lead-more">The project also implements WebTransport, <span class="qg-nw">CONNECT-UDP</span> and <span class="qg-nw">CONNECT-IP</span>.</span>

examples:
  - name: HTTP/3 server
    code: |
      mux := http.NewServeMux()
      mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
      	fmt.Fprintf(w, "Hello over %s\n", r.Proto)
      })

      // HTTP/3 runs over QUIC, on UDP port 443
      server := http3.Server{
      	Addr:    ":443",
      	Handler: mux,
      }
      err := server.ListenAndServeTLS("cert.pem", "key.pem")
    link: /docs/http3/server/
  - name: HTTP/3 client
    code: |
      tr := &http3.Transport{}
      defer tr.Close()
      client := &http.Client{
      	Transport: tr,
      }

      resp, err := client.Get("https://quic-go.net/")
      // resp.Proto == "HTTP/3.0"
    link: /docs/http3/client/
  - name: QUIC
    code: |
      ln, err := quic.ListenAddr(":4242", tlsConf, &quic.Config{})
      // ...
      conn, err := ln.Accept(ctx)
      // ...
      str, err := conn.AcceptStream(ctx)
      // ...
      io.Copy(str, str) // echo everything back to the peer
    link: /docs/quic/server/
  - name: WebTransport
    code: |
      s := webtransport.Server{
      	H3: &http3.Server{
      		Addr:      ":443",
      		TLSConfig: http3.ConfigureTLSConfig(&tls.Config{}),
      	},
      }

      http.HandleFunc("/wt", func(w http.ResponseWriter, r *http.Request) {
      	sess, err := s.Upgrade(w, r)
      	// ...
      	str, err := sess.AcceptStream(r.Context())
      	// ...
      })
      err := s.ListenAndServeTLS("cert.pem", "key.pem")
    link: /docs/webtransport/server/

users:
  # The grid fills row by row: on wide screens the first eight entries are the top row and the next
  # eight the bottom row. Logos of similar width share a column so that both rows fit.
  - name: Caddy
    # Logo source: https://github.com/caddyserver/website, src/resources/images/logo-light.svg and logo-dark.svg (unmodified).
    url: https://github.com/caddyserver/caddy
    logo: caddy.svg
    dark: caddy-dark.svg
    height: 30
  - name: Cloudflare (cloudflared)
    # Logo source: https://www.cloudflare.com/img/logo-cloudflare-dark.svg (light) and logo-cloudflare.svg (dark), unmodified.
    url: https://github.com/cloudflare/cloudflared
    logo: cloudflare.svg
    dark: cloudflare-dark.svg
    height: 44
  - name: Ethereum (Prysm)
    # Logo source: https://ethereum.org/assets/ (CC BY 4.0), ethereum-logo-landscape-purple.svg, viewBox cropped to the logo.
    url: https://github.com/OffchainLabs/prysm
    logo: ethereum.svg
    height: 34
  - name: Syncthing
    # Logo source: https://github.com/syncthing/syncthing, assets/logo-horizontal.svg (dark: #0891D1 changed to #FFFFFF).
    url: https://github.com/syncthing/syncthing
    logo: syncthing.svg
    dark: syncthing-dark.svg
    height: 30
  - name: go-libp2p
    # Logo source: https://github.com/libp2p/blog, src/.vuepress/theme/svg-icon/libp2p-logo.svg, viewBox cropped to the logo (light: white text changed to #000000; dark: original colors).
    url: https://github.com/libp2p/go-libp2p
    logo: libp2p.svg
    dark: libp2p-dark.svg
    height: 32
  - name: LiveKit
    # Logo source: https://livekit.com/brand (brand-assets.zip), svg/LK_wordmark_dark_lightbg.svg and LK_wordmark_darkbg.svg, unmodified.
    url: https://github.com/livekit/livekit
    logo: livekit.svg
    dark: livekit-dark.svg
    height: 24
  - name: Centrifugo
    # Logo source: https://centrifugal.dev/img/logo.svg (symbol only, so the name is shown as text next to it); added viewBox="0 0 500 500" (dark: ring #393940 changed to #FFFFFF).
    url: https://github.com/centrifugal/centrifugo
    logo: centrifugo.svg
    dark: centrifugo-dark.svg
    height: 30
    label: true
  - name: OONI Probe
    # Logo source: https://github.com/ooni/design-system, svgs/logos/Probe-HorizontalColor.svg and
    # Probe-HorizontalMonochromeInverted.svg (CC BY-SA 4.0, OONI / The Tor Project), unmodified.
    url: https://github.com/ooni/probe-cli
    logo: ooni-probe.svg
    dark: ooni-probe-dark.svg
    height: 26
  - name: Traefik
    # Logo source: the Traefik Labs wordmark inlined in the header of https://traefik.io/ (added viewBox="0 0 160 32"; dark: text #03192D changed to #FFFFFF).
    url: https://github.com/traefik/traefik
    logo: traefik.svg
    dark: traefik-dark.svg
    height: 25
  - name: Lantern
    # Logo source: the header logo of https://lantern.io/ (img/lantern.svg and img/lantern-dark.svg), unmodified.
    # quic-go is used by Unbounded (getlantern/unbounded, clientcore/quic.go), Lantern's optional peer-to-peer transport.
    url: https://github.com/getlantern/lantern
    logo: lantern.svg
    dark: lantern-dark.svg
    height: 26
  - name: AdGuard Home
    # Logo source: https://github.com/AdguardTeam/AdGuardHome, doc/adguard_home_lightmode.svg and adguard_home_darkmode.svg (unmodified).
    url: https://github.com/AdguardTeam/AdGuardHome
    logo: adguard-home.svg
    dark: adguard-home-dark.svg
    height: 32
  - name: Formal
    # Logo source: the header logo inlined on https://www.formal.ai/ (symbol only, so the name is shown as text next to it); added the xmlns attribute it needs as a standalone file.
    url: https://www.formal.ai/
    logo: formal.svg
    height: 30
    label: true
  - name: frp
    # Logo source: https://github.com/gofrp/frp-doc, assets/icons/logo.svg (the gofrp.org header logo, CC BY 4.0), unmodified
    # (symbol only, so the name is shown as text next to it).
    url: https://github.com/fatedier/frp
    logo: frp.svg
    height: 30
    label: true
  - name: MediaMTX
    # Logo source: the header logo of https://mediamtx.org/ (assets/logo.CDGaJiBm.svg), unmodified (dark: #1a65b7 changed to #FFFFFF).
    url: https://github.com/bluenviron/mediamtx
    logo: mediamtx.svg
    dark: mediamtx-dark.svg
    height: 36
  - name: NetBird
    # Logo source: https://netbird.io/press (press kit), Netbird_Dark.svg (light) and Netbird_Light.svg (dark), unmodified.
    url: https://github.com/netbirdio/netbird
    logo: netbird.svg
    dark: netbird-dark.svg
    height: 24
  - name: Hysteria
    # Logo source: https://github.com/HyNetworks/hysteria, media-kit/svg/light bg 1.svg and dark bg 1.svg, unmodified.
    # Hysteria uses its own fork of quic-go (apernet/quic-go).
    url: https://github.com/HyNetworks/hysteria
    logo: hysteria.svg
    dark: hysteria-dark.svg
    height: 22

protocols:
  # Sources: https://www.rfc-editor.org/rfc/rfc9000.html#section-7 (transport and TLS 1.3 handshakes combined: one round trip),
  # https://www.rfc-editor.org/rfc/rfc9000.html#section-2 (streams delivered independently of each other),
  # https://www.rfc-editor.org/rfc/rfc9000.html#section-5.1 and #section-9 (connection IDs, connection migration),
  # https://www.rfc-editor.org/rfc/rfc9221.html#section-2 (unreliable datagrams).
  - name: QUIC
    package: quic-go
    docs: /docs/quic/
    repo: https://github.com/quic-go/quic-go
    summary: >-
      Replaces TLS over TCP, with one-round-trip setup, independent streams, connection migration and unreliable datagrams.
    specs: [RFC 9000, RFC 9001, RFC 9002, RFC 9221, RFC 9369, RFC 8899]
  # Sources: https://www.rfc-editor.org/rfc/rfc9114.html#section-1.1 (HTTP/2 over TCP: one lost packet stalls every request),
  # https://www.rfc-editor.org/rfc/rfc9114.html#section-2 (one QUIC stream per request).
  - name: HTTP/3
    package: quic-go/http3
    docs: /docs/http3/
    repo: https://github.com/quic-go/quic-go/tree/master/http3
    summary: >-
      Unlike HTTP/2 over TCP, a lost packet only stalls the requests whose data it carried.
    specs: [RFC 9114, RFC 9204, RFC 9218, RFC 9297]
  # Source: https://datatracker.ietf.org/doc/html/draft-ietf-webtrans-overview#section-1.1
  # (WebSocket: single ordered reliable stream of messages; WebTransport: multiple streams and datagrams).
  - name: WebTransport
    package: webtransport-go
    docs: /docs/webtransport/
    repo: https://github.com/quic-go/webtransport-go
    summary: >-
      Gives a web page independent streams and unreliable datagrams, where a WebSocket has one ordered stream.
    specs: [draft-ietf-webtrans-http3]
  # Source: https://www.rfc-editor.org/rfc/rfc9298.html#section-1 (CONNECT only tunnels TCP; CONNECT-UDP tunnels UDP, including QUIC).
  - name: CONNECT-UDP
    package: masque-go
    docs: /docs/connect-udp/
    repo: https://github.com/quic-go/masque-go
    summary: >-
      HTTP's CONNECT method only tunnels TCP; <span class="qg-nw">CONNECT-UDP</span> tunnels UDP, including QUIC connections.
    specs: [RFC 9298]
  # Sources: https://www.rfc-editor.org/rfc/rfc9484.html#section-1 (tunnels IP packets through an HTTP server),
  # https://www.rfc-editor.org/rfc/rfc9484.html#section-8.1 and #section-8.2 (remote-access and site-to-site VPN),
  # https://www.rfc-editor.org/rfc/rfc9114.html#section-3.1 and https://www.rfc-editor.org/rfc/rfc9110.html#section-4.2.2 (default port 443),
  # https://blog.cloudflare.com/zero-trust-warp-with-a-masque/ (a VPN client moved from WireGuard to MASQUE).
  - name: CONNECT-IP
    package: connect-ip-go
    repo: https://github.com/quic-go/connect-ip-go
    summary: >-
      Tunnels IP packets over HTTP/3, usually on UDP port 443, in place of IPsec or WireGuard.
    specs: [RFC 9484]
---
