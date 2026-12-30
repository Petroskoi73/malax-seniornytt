"""Visar telefonkatalogen från data/contacts.json utan AI-anrop."""
import html
import json
import re
from pathlib import Path

CONTACTS_FILE = Path(__file__).resolve().parents[1] / 'data' / 'contacts.json'


def load_contacts(path=CONTACTS_FILE):
    """Läs och kontrollera kontaktlistan. Felaktig data ska inte visas."""
    if not Path(path).exists():
        return []
    with Path(path).open(encoding='utf-8') as f:
        contacts = json.load(f)
    if not isinstance(contacts, list):
        raise ValueError('contacts.json måste innehålla en lista')
    for contact in contacts:
        if not isinstance(contact, dict) or not all(contact.get(k) for k in ('name', 'phone', 'source')):
            raise ValueError('Varje kontakt måste ha name, phone och source')
        if not re.fullmatch(r'[0-9 +()\-]{5,24}', contact['phone']):
            raise ValueError('Ogiltigt telefonnummer i contacts.json')
        if not contact['source'].startswith('https://'):
            raise ValueError('Kontaktens källa måste vara en https-adress')
    return sorted(contacts, key=lambda c: c.get('priority', 999))


def render_contacts(contacts):
    """Skapa säker, lättläst HTML. En vanlig länk används som diskret källa."""
    if not contacts:
        return '<section id="telefon" class="directory"><h2>☎️ Telefon och tidsbokning</h2><p>Telefonkatalogen uppdateras.</p></section>'

    cards = []
    for c in contacts:
        phone = html.escape(c['phone'])
        href = 'tel:' + re.sub(r'[^0-9+]', '', c['phone'])
        seasonal = '<strong class="season">Säsongsnummer: kontrollera inför nästa säsong.</strong>' if c.get('seasonal') else ''
        cards.append(
            '<div class="contact-card">'
            f'<h3>{html.escape(c["name"])}</h3>'
            f'<a class="phone" href="{html.escape(href, quote=True)}">{phone}</a>'
            f'<p>{html.escape(c.get("description", ""))}</p>'
            f'<p class="hours">Telefontid: {html.escape(c.get("hours", "Kontrollera hos tjänsten"))}</p>'
            f'{seasonal}'
            f'<small>Källa: <a href="{html.escape(c["source"], quote=True)}" target="_blank" rel="noopener noreferrer">Officiell kontaktinformation ↗</a>'
            f' · Kontrollerad {html.escape(c.get("checked_at", "datum saknas"))}</small>'
            '</div>'
        )
    first = contacts[0]
    first_tel = 'tel:' + re.sub(r'[^0-9+]', '', first['phone'])
    return (
        '<section id="telefon" class="directory" aria-labelledby="contacts-heading">'
        '<h2 id="contacts-heading">☎️ Telefon och tidsbokning</h2>'
        '<div class="featured"><strong>Behöver du boka tid till hälsovården?</strong><br>'
        f'<a class="phone" href="{html.escape(first_tel, quote=True)}">{html.escape(first["phone"])}</a>'
        '<p>Ring för bedömning av vårdbehov och hjälp att boka mottagningstid.</p></div>'
        '<details><summary>Visa alla telefonnummer</summary>'
        + ''.join(cards)
        + '</details><p class="directory-note">Telefonnummer och telefontider kan ändras. '
        'Kontrollera viktiga uppgifter hos välfärdsområdet.</p></section>'
    )
