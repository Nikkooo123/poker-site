"""Server-rendered shell for the public directory and its two personal lists."""
from html import escape
import json
import secrets

from auth.profile_view import render_account_menu
from brand import (DIRECTORY_ICONS, DIRECTORY_TABS, OFFICIAL_PARTNER_LABEL,
                   PARTNER_NOTICE, OWNER_NOTICE, render_shared_styles, render_site_footer)
from directory_preferences import BLINDS, saved_filters
from favorite_clubs import catalogue_attribute, club_catalogue, club_record
from player_access import directory_access, render_trial_notice

PLATFORMS = {'pppoker': 'PPPoker', 'pokerbros': 'PokerBros', 'clubgg': 'Club GG', 'xpoker': 'X-Poker'}
GAMES = ('NLH', 'PLO4', 'PLO5', 'PLO6', 'OFC', 'DB')
ICONS = {
    **DIRECTORY_ICONS,
    'filters': '<path d="M2 5h8m5 0h7M2 12h13m5 0h2M2 19h3m5 0h12"/><circle cx="12.5" cy="5" r="2.4"/><circle cx="17.5" cy="12" r="2.4"/><circle cx="7.5" cy="19" r="2.4"/>',
    'search': '<circle cx="10" cy="10" r="8"/><path d="m16 16 6 6"/>',
    'waves': '<path d="M3 8q3 4 0 8M9 5q5 7 0 14M16 2q7 10 0 20"/>',
    'lock': '<rect x="5" y="10" width="14" height="12" rx="3" fill="currentColor"/><path stroke-width="3" d="M7 10V7a5 5 0 0 1 10 0v3"/><path d="M12 15v3" stroke="#242524" stroke-width="3"/>',
    'sort': '<path class="up" d="M6 21V3m-4 4 4-4 4 4"/><path class="down" d="M18 3v18m-4-4 4 4 4-4"/>',
    'telegram': '<path fill="currentColor" stroke="none" d="M21.75 4.58 18.6 19.47c-.24 1.06-.9 1.32-1.83.81l-5.26-3.87-2.54 2.44c-.28.28-.52.52-1.06.52l.38-5.37 9.76-8.82c.42-.37-.1-.58-.65-.22L5.33 12.57.14 10.95c-1.13-.35-1.15-1.13.23-1.67L20.6 1.49c.94-.34 1.76.23 1.15 3.09Z" transform="translate(1 1)"/>',
    'close': '<path d="m5 5 14 14M19 5 5 19"/>',
    'plus': '<path d="M12 4v16M4 12h16"/>',
}


def icon(name):
    return f'<svg class="ico ico-{name}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def game_button(game):
    if game not in GAMES:
        return ''
    label = {'DB': 'Double board', 'OFC': 'Open-face Chinese poker'}.get(game, game)
    return (f'<button class="game-filter-btn" data-game="{game}" aria-pressed="false" '
            f'title="{label}"><i></i>{game}</button>')


def blinds_select(select_id, label, players=False):
    values = range(1, 10) if players else BLINDS
    accessible = ('Players ' if players else 'Big blind ') + ('minimum' if label == 'Min' else 'maximum')
    options = ''.join(f'<option>{v}</option>' for v in values)
    return f'<select id="{select_id}" aria-label="{accessible}"><option value="">{label}</option>{options}</select>'


def filters():
    games = ''.join(game_button(game) for game in GAMES)
    networks = ''.join(f'<label><input type="checkbox" value="{key}"><i class="platform {key}"></i>{label}</label>'
                       for key, label in PLATFORMS.items())
    ranges = ''.join(f'<section><h3>{label}</h3><div class="pair">'
                     + ''.join(blinds_select(f'{key}-{limit}', limit.title(), key == 'players') for limit in ('min','max'))
                     + '</div></section>' for key, label in [('blinds','Blinds (BB)'), ('players','Players')])
    return f"""
    <div id="filters">
      <div class="filter-head"><h2 id="filter-title">{icon('filters')}Filters</h2>
        <button id="clear-filters">Reset</button><button class="close mobile-only" aria-label="Close filters">{icon('close')}</button>
      </div>
      <label class="toggle" id="mine-toggle" hidden>
        <input id="mine-only" type="checkbox" role="switch"> My clubs only
      </label>
      <section><h3>Game type</h3><div class="game-grid">{games}</div></section>
      <section><h3>Platforms</h3><div class="networks">{networks}</div></section>
      <div class="live-only">
        {ranges}
        <div class="pair sizes"><button data-size="heads_up" aria-pressed="false">Heads Up</button>
           <button data-size="multiway" aria-pressed="false">Multiway</button></div>
        <label class="toggle desktop-only" title="Indicative only. 1 USDT ≈ 1 USD. Blind filters use club units.">
          <input id="usd-mode" type="checkbox" role="switch"> Show USDT equivalent</label>
      </div>
      <div class="list-only">
        <section><h3>Activity</h3><label class="toggle"><input id="live-only" type="checkbox" role="switch">Live tables only</label></section>
        <section><h3>Sort by</h3><select id="club-sort" aria-label="Sort clubs by">
          <option value="tables">Most active</option><option value="players">Most players</option>
          <option value="name">Name A–Z</option><option value="recent">Recently added</option>
        </select></section>
      </div>
      <div class="apply mobile-only"><button id="apply-filters">Apply filters</button></div>
    </div>"""


def lobby(cards, tables, clubs, request, user, script):
    access = directory_access(user)
    user_id = (user or {}).get('email') or (user or {}).get('username') or 'guest'
    csrf = request.session.setdefault('account_csrf', secrets.token_urlsafe(32)) if user and request else ''
    records = club_catalogue(tables, clubs) if access else []
    # Expose only display data; no contacts, club codes, subscription or owner documents.
    unions = {}
    if access:
        for item in [*clubs, *tables]:
            record = club_record(item)
            if record and item.get('union_name'):
                unions[record['key']] = str(item['union_name'])[:120]
    catalogue = [dict(r, union=unions.get(r['key'], '')) for r in records]
    account = render_account_menu(user, compact=True) if user else '<a class="signin" href="/signin_login">Sign in →</a>'
    symbols = ''.join(f'<symbol id="i-{key}" viewBox="0 0 24 24">{value}</symbol>' for key, value in ICONS.items())
    tabs = ''.join(f'<a href="#{key}" data-tab="{key}">{icon(img)}{label}</a>' for key,img,label in DIRECTORY_TABS)
    guest_link = '<a href="/signin_login">Sign in</a>' if not user else ''
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b0c0d"><title>Live tables · TableRadar</title>
{render_shared_styles()}<link rel="icon" href="/assets/lobby/radar-mark.svg"><link rel="stylesheet" href="/assets/lobby/lobby.css?v=16">
<script src="/assets/lobby/lobby.js?v=6" defer></script>
</head>
<body data-username="{escape(str(user_id))}" data-filter-csrf="{escape(csrf)}"
 data-filters="{escape(json.dumps(saved_filters(user)))}" data-club-catalogue="{catalogue_attribute(catalogue)}"
 data-access="{int(access)}" data-view="live">
<svg class="symbols" aria-hidden="true" width="0" height="0"><defs>{symbols}
  <linearGradient id="seat-fill" x1="100%" y1="100%" x2="0%" y2="0%">
    <stop stop-color="#00f9e8"/><stop offset="1" stop-color="#00beb7"/>
  </linearGradient>
</defs></svg>
<header class="topbar"><div class="top-inner">
  <a class="brand" href="#live" aria-label="TableRadar home"><i></i><span>Table<b>Radar</b></span>
  <strong>LIVE</strong></a>
  <nav class="tabs" aria-label="Directory">{tabs}</nav>
  {account}
</div></header>
<main class="layout">
  <aside id="desktop-filters" aria-label="Filters">{filters()}</aside>
  <div class="directory">
    <div class="hero">
      <div class="heading"><h1><span id="page-heading">Live tables</span>{icon('waves')}</h1>
      <p>Find active poker tables</p></div>
      <div class="search-line">
        <label class="search">{icon('search')}<input type="search" id="club-search" maxlength="120"
          placeholder="Search club" aria-label="Search club" autocomplete="off"></label>
        <button id="add-club">{icon('plus')}Add club</button>
        <button id="open-filters" class="mobile-only" aria-haspopup="dialog">{icon('filters')}Filters</button>
      </div>
    </div>
    {render_trial_notice(user) if user else ''}
    <div class="live-only">
      <div id="club-scope" hidden><button id="back-clubs">← Back</button><strong></strong><button id="show-all">All tables ×</button></div>
      <div class="table-head">
        <button id="sort-players">Players {icon('sort')}</button>
        <span id="table-count" aria-live="polite"></span>
        <button id="sort-blinds">Blinds {icon('sort')}</button>
        <span class="club-caption">Club / Union</span>
        <label class="toggle mobile-only"><input type="checkbox" id="mobile-usd" role="switch"> USDT</label>
      </div>
      <div id="tables-wrap">{cards}</div>
      <div class="empty" id="table-empty" hidden></div>
      <div id="load-more-wrap"><button id="load-more-btn" hidden>Show more tables</button></div>
    </div>
    <div class="list-only"><div id="club-grid"></div><div class="empty" id="club-empty" hidden></div></div>
    <p class="rates live-only">Indicative amounts use 1 USDT ≈ 1 USD. Blinds are filtered in club units.
       <a href="https://www.exchangerate-api.com/" target="_blank" rel="noopener noreferrer">Rates by ExchangeRate-API</a></p>
  </div>
</main>
<dialog id="filter-sheet" aria-labelledby="filter-title"></dialog>
<dialog id="picker" aria-labelledby="picker-title">
  <div class="dialog-head"><h2 id="picker-title">Add club</h2><button class="close" aria-label="Close club search">{icon('close')}</button></div>
  <label class="search">{icon('search')}<input id="picker-search" type="search" aria-label="Search all clubs" placeholder="Search all clubs" maxlength="120" autofocus></label>
  <div id="choices"></div>
</dialog>
<dialog id="club-actions" aria-labelledby="actions-title">
  <div class="dialog-head"><h2 id="actions-title"></h2><button class="close" aria-label="Close club actions">{icon('close')}</button></div>
  <button id="membership-action">Remove from My clubs</button>
</dialog>
<div id="table-name-tip" role="tooltip" hidden></div>
<div id="tr-name-tooltip" role="tooltip" hidden></div>
<div popover id="guest-access"><h2>Unlock club and table details</h2>
  <p>Verify your email and phone number and start your 14-day Free Trial to view club and table details.</p>
  <a href="{'/verify-account' if user else '/signup'}">{'Verify and start Free Trial' if user else 'Create account'}</a>
  {guest_link} <button popovertarget="guest-access" popovertargetaction="hide">Close</button>
</div>
<dialog id="join-modal-overlay" aria-labelledby="join-club-title">
  <div class="dialog-head"><h2 id="join-club-title"></h2><button class="close" aria-label="Close join options">{icon('close')}</button></div>
  <p>Choose who to contact on Telegram</p>
  <section>
    <h3 id="join-affiliate-name" data-default="{escape(OFFICIAL_PARTNER_LABEL)}"></h3>
    <p>{escape(PARTNER_NOTICE)}</p>
    <a id="join-affiliate-link" target="_blank" rel="noopener noreferrer">
      {icon('telegram')}<span>Contact official partner</span></a>
  </section>
  <section>
    <h3 id="join-owner-name"></h3>
    <p>{escape(OWNER_NOTICE)}</p>
    <a id="join-owner-link" target="_blank" rel="noopener noreferrer">
      {icon('telegram')}<span>Contact club owner</span></a>
  </section>
</dialog>
<div id="notice" role="status" hidden></div>
{render_site_footer()}
{script}
</body></html>"""
