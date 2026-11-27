#!/usr/bin/env python3
import argparse
import html
import shutil
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from xml.sax.saxutils import escape


def normalize_server_url(value):
    value = value.strip()
    if not value or any(char.isspace() for char in value):
        raise ValueError("Enter a server URL without spaces.")

    parsed = urlsplit(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Server URL must start with http:// or https:// and include a host.")
    if parsed.username or parsed.password:
        raise ValueError("Do not include credentials in the server URL.")
    if parsed.query or parsed.fragment:
        raise ValueError("Server URL must not include a query string or fragment.")
    try:
        parsed.port
    except ValueError as error:
        raise ValueError("Server URL has an invalid port.") from error

    path = parsed.path.rstrip("/") or "/"
    server_url = urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))
    origin = urlunsplit((parsed.scheme, parsed.netloc, "", "", ""))
    return server_url, origin


def main():
    parser = argparse.ArgumentParser(description="Generate a Samsung Tizen TV launcher for a Lampac server.")
    parser.add_argument("--server-url", required=True)
    parser.add_argument("--icon", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    server_url, origin = normalize_server_url(args.server_url)
    if not args.icon.is_file():
        parser.error("Tizen icon file does not exist: {}".format(args.icon))

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    escaped_origin = escape(origin, {'"': "&quot;"})
    config = """<?xml version="1.0" encoding="UTF-8"?>
<widget xmlns="http://www.w3.org/ns/widgets"
        xmlns:tizen="http://tizen.org/ns/widgets"
        id="http://lampac.tv/Lampac"
        version="1.0.0"
        viewmodes="maximized">
    <name>Lampac</name>
    <icon src="icon.png"/>
    <content src="index.html"/>
    <access origin="{origin}" subdomains="true"/>
    <feature name="http://tizen.org/feature/screen.size.normal.1080.1920"/>
    <tizen:application id="Lmpac6TV01.Lampac" package="Lmpac6TV01" required_version="2.3"/>
    <tizen:privilege name="http://tizen.org/privilege/internet"/>
    <tizen:privilege name="http://tizen.org/privilege/application.launch"/>
    <tizen:metadata key="http://samsung.com/tv/metadata/prelaunch.support" value="true"/>
    <tizen:profile name="tv"/>
    <tizen:setting screen-orientation="landscape"
                   context-menu="enable"
                   background-support="disable"
                   encryption="disable"
                   install-location="auto"
                   hwkey-event="enable"/>
</widget>
""".format(origin=escaped_origin)
    page = """<!doctype html>
<html lang="uk">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Lampac</title>
    <style>
        html, body {{ width:100%; height:100%; margin:0; overflow:hidden; background:#03050a; color:#fff; font-family:Arial,sans-serif; }}
        body {{ display:grid; place-items:center; }}
        .welcome {{ position:relative; width:100%; height:100%; display:grid; place-items:center; overflow:hidden; background:radial-gradient(circle at 50% 45%,rgba(31,118,204,.22),transparent 26%),linear-gradient(90deg,rgba(0,0,0,.9),rgba(3,5,10,.5) 35%,rgba(3,5,10,.56) 65%,rgba(0,0,0,.92)); }}
        .welcome:after {{ content:""; position:absolute; inset:-20%; pointer-events:none; background:linear-gradient(108deg,transparent 0 47%,rgba(255,216,0,.5) 49%,rgba(38,139,255,.52) 50%,transparent 53%); opacity:.7; animation:lines 5.5s ease-in-out infinite alternate; }}
        .logo {{ z-index:1; font-family:"Arial Black",Arial,sans-serif; font-size:min(12vw,8.8em); font-weight:900; letter-spacing:.12em; color:#ffd800; text-shadow:-.045em 0 #268bff,0 0 .45em #000; animation:title 3.8s ease-in-out infinite; }}
        .logo span {{ color:#268bff; text-shadow:.045em 0 #ffd800,0 0 .45em #000; }}
        .launch {{ position:absolute; z-index:2; bottom:6%; left:50%; transform:translateX(-50%); color:#fff; font-size:24px; opacity:.85; }}
        @keyframes title {{ 0%{{opacity:.66;transform:scale(.985)}} 45%{{opacity:.96;transform:scale(1.015)}} 100%{{opacity:.78;transform:scale(1)}} }}
        @keyframes lines {{ from{{transform:translateX(-1.5%)}} to{{transform:translateX(1.5%)}} }}
    </style>
</head>
<body>
    <main class="welcome">
        <div class="logo">Lampa<span>c</span></div>
        <a id="launch" class="launch" href="{url}">Запустити Lampac</a>
    </main>
    <script>
        window.setTimeout(function () {{
            window.location.replace(document.getElementById("launch").href);
        }}, 1800);
    </script>
</body>
</html>
""".format(url=html.escape(server_url, quote=True))

    (output / "config.xml").write_text(config, encoding="utf-8")
    (output / "index.html").write_text(page, encoding="utf-8")
    shutil.copyfile(args.icon, output / "icon.png")
    print("Prepared Lampac Tizen app for {}".format(server_url))


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error))
