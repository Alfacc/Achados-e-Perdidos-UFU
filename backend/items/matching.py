"""SCRUM-18: encontra objetos parecidos e gera avisos para quem perdeu.

Regra (simples e fácil de explicar):
- um objeto PERDIDO e um ENCONTRADO, ambos em aberto;
- da mesma categoria e de donos diferentes;
- o objeto foi encontrado no mesmo dia ou depois de ter sido perdido;
- os textos se parecem: pelo menos 1 palavra em comum nos títulos,
  ou pelo menos 2 palavras em comum somando título + descrição.

Palavras são comparadas sem acento, em minúsculas, sem plural simples ("s" final)
e ignorando palavras curtas/comuns ("de", "com", "para"...).
"""

import re
import unicodedata

from .models import Item, Notification

STOPWORDS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "da", "do", "das", "dos",
    "em", "na", "no", "nas", "nos", "com", "sem", "por", "para", "pra", "pela", "pelo",
    "que", "e", "ou", "meu", "minha", "meus", "minhas", "seu", "sua", "seus", "suas",
    "cor", "tipo", "perto", "perdi", "achei", "encontrei", "objeto", "bloco", "sala",
}


def _normalize(word):
    word = unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode()
    if len(word) > 3 and word.endswith("s"):
        word = word[:-1]
    return word


def keywords(text):
    words = re.findall(r"\w+", (text or "").lower())
    result = set()
    for w in words:
        w = _normalize(w)
        if len(w) >= 3 and w not in STOPWORDS and not w.isdigit():
            result.add(w)
    return result


def is_similar(lost, found):
    lost_title, found_title = keywords(lost.title), keywords(found.title)
    if lost_title & found_title:
        return True
    lost_all = lost_title | keywords(lost.description)
    found_all = found_title | keywords(found.description)
    return len(lost_all & found_all) >= 2


def create_match_notifications(item):
    """Chamada logo depois de cadastrar um objeto. Devolve quantos avisos foram criados."""
    if item.status != Item.Status.OPEN:
        return 0

    candidates = Item.objects.filter(
        category_id=item.category_id, status=Item.Status.OPEN
    ).exclude(owner_id=item.owner_id)

    if item.type == Item.Type.FOUND:
        # Avisa quem perdeu algo antes (ou no mesmo dia) em que este foi encontrado.
        candidates = candidates.filter(type=Item.Type.LOST, date_occurred__lte=item.date_occurred)
        pairs = [(lost, item) for lost in candidates if is_similar(lost, item)]
    else:
        # Quem acabou de cadastrar um perdido também é avisado se já existir um encontrado parecido.
        candidates = candidates.filter(type=Item.Type.FOUND, date_occurred__gte=item.date_occurred)
        pairs = [(item, found) for found in candidates if is_similar(item, found)]

    notifications = [
        Notification(user_id=lost.owner_id, lost_item=lost, found_item=found) for lost, found in pairs
    ]
    # ignore_conflicts: a UniqueConstraint garante um aviso só por par.
    Notification.objects.bulk_create(notifications, ignore_conflicts=True)
    return len(notifications)