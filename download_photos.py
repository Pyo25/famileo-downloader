#!/usr/bin/env python3
"""Download all photos from a Famileo account to a local folder."""

import argparse
import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.famileo.com"


def log(msg):
    print(msg, flush=True)


def authenticate(session, username, password):
    """Login to Famileo via form submission (handles CSRF token automatically)."""
    log("[auth] Connexion en cours...")
    resp = session.get(f"{BASE_URL}/login")
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    form = soup.find("form")
    if not form:
        sys.exit("Impossible de trouver le formulaire de login sur famileo.com")

    payload = {}
    for inp in form.find_all("input"):
        name = inp.get("name")
        if name:
            payload[name] = inp.get("value", "")

    payload["_username"] = username
    payload["_password"] = password

    action = form.get("action") or "/login_check"
    if not action.startswith("http"):
        action = BASE_URL + action

    resp = session.post(action, data=payload)
    resp.raise_for_status()

    # Verify login succeeded by calling the API
    check = session.get(f"{BASE_URL}/api/user/pad")
    if check.status_code != 200:
        sys.exit("Echec de l'authentification. Verifiez vos identifiants.")

    log("[auth] Authentification reussie.")


def fetch_pads(session):
    """Fetch the list of pads (family groups)."""
    resp = session.get(f"{BASE_URL}/api/user/pad")
    resp.raise_for_status()
    pads = resp.json()["pads"]
    for p in pads:
        log(f"[pads] {p['pad_name']} (id: {p['pad_id']})")
    log(f"[pads] {len(pads)} pad(s) trouve(s)")
    return pads


def sanitize_filename(name):
    """Remove characters that are problematic in filenames."""
    return re.sub(r'[/:*?"<>|]', "-", name)


def fetch_and_download_photos(session, pad, dest_dir):
    """Fetch photos page by page and download each one immediately."""
    pad_id = pad["pad_id"]
    pad_name = pad["pad_name"]

    folder = dest_dir / sanitize_filename(pad_name)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = None
    total_downloaded = 0
    total_skipped = 0
    count = 0
    page = 0

    while True:
        page += 1
        url = f"{BASE_URL}/api/galleries/{pad_id}?type=all"
        if timestamp:
            url += f"&timestamp={timestamp}"

        resp = session.get(url)
        resp.raise_for_status()
        data = resp.json()

        photos = data.get("gallery", [])
        nb_total = data.get("nb_all_image", 0)

        if not photos:
            break

        for photo in photos:
            count += 1
            date_time = photo["created_at"][:16]
            author = f"{photo['firstname']} {photo['lastname']}"
            filename = sanitize_filename(f"{date_time} {author}.jpg")
            filepath = folder / filename

            if filepath.exists():
                total_skipped += 1
                log(f"[{pad_name}] [{count}/{nb_total}] Deja present: {filename}")
                continue

            img_resp = session.get(photo["image"], stream=True)
            img_resp.raise_for_status()

            bytes_written = 0
            with open(filepath, "wb") as f:
                for chunk in img_resp.iter_content(chunk_size=8192):
                    f.write(chunk)
                    bytes_written += len(chunk)

            total_downloaded += 1
            log(f"[{pad_name}] [{count}/{nb_total}] {filename} ({bytes_written} octets)")

        timestamp = photos[-1]["created_at"]
        if count >= nb_total:
            break

    log(f"[{pad_name}] Termine: {total_downloaded} telechargees, {total_skipped} deja presentes")


def main():
    parser = argparse.ArgumentParser(
        description="Telecharge toutes les photos d'un compte Famileo."
    )
    parser.add_argument("--username", "-u", required=True, help="Email Famileo")
    parser.add_argument("--password", "-p", required=True, help="Mot de passe Famileo")
    parser.add_argument(
        "--output",
        "-o",
        default="./photos",
        help="Dossier de destination (defaut: ./photos)",
    )
    args = parser.parse_args()

    dest_dir = Path(args.output).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    log(f"[main] Dossier de sortie: {dest_dir}")

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    authenticate(session, args.username, args.password)
    pads = fetch_pads(session)

    for pad in pads:
        fetch_and_download_photos(session, pad, dest_dir)

    log("[main] Termine!")


if __name__ == "__main__":
    main()
