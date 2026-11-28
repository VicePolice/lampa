#!/usr/bin/env python3
import argparse
import html
import shutil
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit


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
    return server_url


def ignore_repository_files(_directory, names):
    excluded = {".git", ".github", "__pycache__", "scripts", "README.md", "SECURITY.md", "Dockerfile", ".dockerignore"}
    return excluded.intersection(names)


def main():
    parser = argparse.ArgumentParser(description="Prepare the bundled Lampa web app for Samsung Tizen TV.")
    parser.add_argument("--server-url", required=True, help="Base URL of the server providing lampainit.js.")
    parser.add_argument("--web-root", required=True, type=Path, help="Path to the Lampa web client checkout.")
    parser.add_argument("--icon", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    server_url = normalize_server_url(args.server_url)
    web_root = args.web_root.resolve()
    source_index = web_root / "index.html"
    if not source_index.is_file():
        parser.error("Lampa web client index.html not found: {}".format(source_index))
    if not args.icon.is_file():
        parser.error("Tizen icon file does not exist: {}".format(args.icon))

    output = args.output.resolve()
    if output == web_root or web_root in output.parents:
        parser.error("Output directory must not be inside the Lampa web client.")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(web_root, output, dirs_exist_ok=True, ignore=ignore_repository_files)

    index_path = output / "index.html"
    index = index_path.read_text(encoding="utf-8")
    local_init_tag = '<script src="/lampainit.js"></script>'
    if index.count(local_init_tag) != 1:
        parser.error("Expected exactly one local /lampainit.js script tag in index.html.")
    init_url = urljoin(server_url.rstrip("/") + "/", "lampainit.js")
    remote_init_tag = '<script src="{}"></script>'.format(html.escape(init_url, quote=True))
    index_path.write_text(index.replace(local_init_tag, remote_init_tag), encoding="utf-8")

    shutil.copyfile(args.icon, output / "icon.png")
    config = """<?xml version="1.0" encoding="UTF-8"?>
<widget xmlns="http://www.w3.org/ns/widgets"
        xmlns:tizen="http://tizen.org/ns/widgets"
        id="http://lampac.tv/Lampac"
        version="1.0.0"
        viewmodes="maximized">
    <name>Lampa</name>
    <icon src="icon.png"/>
    <content src="index.html"/>
    <access origin="*" subdomains="true"/>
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
"""
    (output / "config.xml").write_text(config, encoding="utf-8")
    print("Prepared bundled Lampa Tizen app with server initialization from {}".format(init_url))


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error))
