import json
import socket
import threading
import urllib.request

import pytest

import web

A, AAAA = b"\x00\x01", b"\x00\x1c"


def dns_query(kind):
    return b"\x12\x34\x01\x00\x00\x01" + bytes(6) + b"\x07captive\x05apple\x03com\x00" + kind + b"\x00\x01"


@pytest.fixture
def board():
    """Serve on free ports of the computer and return them."""
    dns, http = web.open_sockets(0, 0)
    threading.Thread(target=web.serve, args=(dns, http, b"the page"), daemon=True).start()
    return dns.getsockname()[1], http.getsockname()[1]


def test_wifi_is_open_and_the_board_is_its_dns_server():
    web.start_wifi()
    wifi = web.network.WLAN.created
    assert wifi.on
    assert wifi.settings["ssid"] == "Tracker"
    assert wifi.addresses[0] == wifi.addresses[3] == web.ADDRESS


def test_dns_says_that_any_name_is_the_board(board):
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(2)
    client.sendto(dns_query(A), ("127.0.0.1", board[0]))
    reply = client.recv(512)
    assert reply[:2] == b"\x12\x34"
    assert reply[6:8] == b"\x00\x01"
    assert reply[-4:] == bytes([192, 168, 4, 1])


def test_dns_has_no_ipv6_address():
    reply = web.dns_reply(dns_query(AAAA))
    assert reply[6:8] == b"\x00\x00"
    assert reply[12:] == dns_query(AAAA)[12:]


def test_serves_the_page_and_the_status(board, monkeypatch):
    monkeypatch.setitem(web.status, "dbm", -40.5)
    url = f"http://127.0.0.1:{board[1]}"
    assert urllib.request.urlopen(url + "/").read() == b"the page"
    assert json.load(urllib.request.urlopen(url + "/status")) == {"searching": False, "dbm": -40.5}


def test_survives_a_phone_that_sends_nothing(board):
    socket.create_connection(("127.0.0.1", board[1])).close()
    assert urllib.request.urlopen(f"http://127.0.0.1:{board[1]}/").read() == b"the page"


@pytest.mark.parametrize("path", [b"/hotspot-detect.html", b"/generate_204"])
def test_internet_checks_open_the_page(path):
    head, body = web.http_reply(b"GET " + path + b" HTTP/1.1\r\n\r\n", b"the page")
    assert head.startswith(b"302")
    assert head.endswith(b"Location: http://192.168.4.1/")
