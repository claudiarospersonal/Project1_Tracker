"""Create the "Tracker" Wi-Fi and show the sonar on any phone that joins it."""

import json
import select
import socket

import _thread
import network

SSID = "Tracker"
ADDRESS = "192.168.4.1"
TX_POWER_DBM = 8  # the phone is next to the receiver, and less power disturbs the LoRa less

# find.py updates it and the page reads it twice per second.
status = {"searching": False, "dbm": None}


def start_wifi():
    wifi = network.WLAN(network.AP_IF)
    wifi.active(True)
    wifi.config(ssid=SSID, security=0, txpower=TX_POWER_DBM)
    # The last address is the DNS server that the phones will use: this board.
    wifi.ifconfig((ADDRESS, "255.255.255.0", ADDRESS, ADDRESS))


def dns_reply(query):
    """Answer that any name is this board, so the phone opens the page by itself."""
    end = 12
    while query[end]:
        end += query[end] + 1
    end += 5  # the zero, the type and the class
    is_ipv4 = query[end - 4 : end - 2] == b"\x00\x01"
    header = query[:2] + b"\x81\x80\x00\x01" + bytes([0, is_ipv4]) + bytes(4)
    reply = header + query[12:end]
    if is_ipv4:
        # Name of the question, type A, class IN, 0 s of cache, 4 bytes.
        reply += b"\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x00\x00\x04"
        reply += bytes(int(number) for number in ADDRESS.split("."))
    return reply


def http_reply(request, page):
    path = request.split(b" ")[1]
    if path == b"/status":
        return b"200 OK\r\nContent-Type: application/json", json.dumps(status).encode()
    if path == b"/":
        return b"200 OK\r\nContent-Type: text/html; charset=utf-8", page
    # Phones ask for a known page to check for internet. A redirect makes them open ours.
    return b"302 Found\r\nLocation: http://" + ADDRESS.encode() + b"/", b""


def answer_dns(dns):
    query, phone = dns.recvfrom(512)
    dns.sendto(dns_reply(query), phone)


def answer_http(http, page):
    phone, _ = http.accept()
    try:
        phone.settimeout(1)
        head, body = http_reply(phone.recv(1024), page)
        phone.sendall(
            b"HTTP/1.1 " + head + b"\r\nCache-Control: no-store\r\nConnection: close\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body
        )
    finally:
        phone.close()


def serve(dns, http, page):
    while True:
        for ready in select.select([dns, http], [], [])[0]:
            try:
                if ready is dns:
                    answer_dns(dns)
                else:
                    answer_http(http, page)
            except (OSError, IndexError):
                pass  # the phone left or sent something else: wait for the next one


def open_sockets(dns_port=53, http_port=80):
    dns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    dns.bind(("0.0.0.0", dns_port))
    http = socket.socket()
    http.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    http.bind(("0.0.0.0", http_port))
    http.listen(4)
    return dns, http


def start():
    """Serve the page in the background, while the radio searches."""
    start_wifi()
    with open("page.html", "rb") as file:
        page = file.read()
    dns, http = open_sockets()
    _thread.stack_size(8192)
    _thread.start_new_thread(serve, (dns, http, page))
    print(f"Join the Wi-Fi {SSID} or open http://{ADDRESS}")
