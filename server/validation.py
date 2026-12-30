import re

CATEGORIES = {
    "tor": "Tor",
    "ekipa": "Ekipa",
    "garaz": "Garaż",
}

IMAGES = {
    "img/08-cbr-bok.jpg",
    "img/07-tor-zakret.jpg",
    "img/13-luk.jpg",
    "img/09-dwoch-na-torze.jpg",
    "img/11-warsztat.jpg",
    "img/14-garaz-rama.jpg",
    "img/10-tor-opony.jpg",
    "img/12-garaz-cbr.jpg",
    "img/01-cbr-port.png",
    "img/02-sunset-helmet.png",
    "img/03-two-riders.png",
    "img/04-gas-station.png",
    "img/05-two-bikes.png",
    "img/06-mirror-river.png",
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_ride(payload):
    errors = {}
    data = payload if isinstance(payload, dict) else {}

    cat = str(data.get("cat", "")).strip()
    if cat not in CATEGORIES:
        errors["cat"] = "Wybierz kategorię: tor, ekipa albo garaż."

    km_raw = data.get("km", "")
    try:
        km = int(km_raw)
    except (TypeError, ValueError):
        km = None
    if km is None or km < 1 or km > 2000:
        errors["km"] = "Kilometry muszą być liczbą od 1 do 2000."

    image = str(data.get("image", "")).strip()
    if image not in IMAGES:
        errors["image"] = "Wybierz zdjęcie z listy."

    if errors:
        return errors, None

    return {}, {
        "cat": cat,
        "tag": CATEGORIES[cat],
        "km": km,
        "image": image,
    }


def validate_contact(payload):
    errors = {}
    data = payload if isinstance(payload, dict) else {}

    name = str(data.get("name", "")).strip()
    if len(name) < 2 or len(name) > 80:
        errors["name"] = "Imię musi mieć od 2 do 80 znaków."

    email = str(data.get("email", "")).strip()
    if not EMAIL_RE.match(email) or len(email) > 120:
        errors["email"] = "Podaj poprawny adres e-mail."

    message = str(data.get("message", "")).strip()
    if len(message) < 10 or len(message) > 2000:
        errors["message"] = "Wiadomość musi mieć od 10 do 2000 znaków."

    if errors:
        return errors, None

    return {}, {"name": name, "email": email, "message": message}
