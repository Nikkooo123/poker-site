from player_access import friends_preview_enabled, join_access, directory_access
from lobby_view import PLATFORMS, game_button, icon, lobby
from favorite_clubs import club_record
from currency_codes import normalize_currency, currency_badge
from usd_blinds import usd_equivalent
from table_features import FEATURES, PRIMARY_FEATURES, render_feature_icon, feature_buttons, render_vpip_badge, extra_vpip_buttons
from brand import BRAND_NAME, OFFICIAL_AFFILIATE_NAME, TELEGRAM_URL, render_site_header, normalize_affiliate_name, render_site_theme, render_site_footer
from html import escape
from membership_plans import PLANS
from auth.profile_view import render_account_menu
import re


def _safe(value, default=""):
    if value is None:
        return default
    return str(value)


def minimum_buyin(value):
    text = _safe(value).strip()
    match = re.fullmatch(r"([£$€]?\s*\d[\d,]*(?:\.\d+)?)\s*(?:[-–—]|to)\s*[£$€]?\s*\d[\d,]*(?:\.\d+)?", text, re.IGNORECASE)
    return match.group(1).strip() if match else text


def _game_label(game: str) -> str:
    game = _safe(game).strip().upper()
    if game in ("PLO 4", "PLO4"):
        return "PLO4"
    if game in ("PLO 5", "PLO5"):
        return "PLO5"
    if game in ("PLO 6", "PLO6"):
        return "PLO6"
    if game == "NLH":
        return "NLH"
    return game or "NLH"


def _parse_big_blind(blinds_text: str) -> float:
    s = _safe(blinds_text).strip()
    if not s:
        return 0.0

    if "(" in s:
        s = s.split("(", 1)[0].strip()

    s = s.replace("-", "/").replace("\\\\", "/").replace("\\", "/")
    parts = [p.strip() for p in s.split("/") if p.strip()]

    if len(parts) >= 2:
        try:
            return float(parts[1])
        except:
            return 0.0

    if len(parts) == 1:
        try:
            return float(parts[0])
        except:
            return 0.0

    return 0.0
def _render_tags(tags_raw: str) -> str:
    raw = _safe(tags_raw).lower()
    selected = {token.strip() for token in raw.split(',')}
    items = []
    if 'demo' in selected:
        items.append('<span class="tr-demo-label" style="display:inline-flex;align-items:center;height:22px;padding:0 5px;border:1px solid #b9d8c855;border-radius:5px;background:#426257;color:#e5f8ed;font-size:9px;font-weight:600">Demo</span>')
    if 'vpip' in raw or 'vipip' in raw or 'vip' in raw:
        match = re.search(r'(?:vpip|vipip|vip)\s*(\d+)', raw)
        items.append(render_vpip_badge(match.group(1) if match else ''))
    items.extend(render_feature_icon(key) for key in ('bomb', 'clock') if key in selected)
    items.extend(render_feature_icon(key) for key in FEATURES if key in selected)
    if not items:
        return ''
    return '<div class="tr-feature-tags" style="width:100%;max-width:208px;margin-top:6px;display:flex;align-items:center;justify-content:flex-end;gap:4px;flex-wrap:nowrap;white-space:nowrap">'+''.join(items)+'</div>'

# =========================
# HELPERS
# =========================

def game_label(game: str) -> str:
    game = (game or "").strip().upper()
    if game == "PLO":
        return "PLO4"
    return game


def game_color(game: str) -> str:
    return {
        "NLH": "#2f7d32",   # darker green
        "PLO4": "#1f4fa8",  # darker blue
        "PLO5": "#1aa7b8",  # darker cyan
        "PLO6": "#6f42c1",  # darker purple
    }.get(game_label(game), "#666666")


def to_number(value: str) -> float:
    value = (value or "").replace(",", ".")
    cleaned = "".join(ch for ch in value if ch.isdigit() or ch == ".")
    try:
        return float(cleaned)
    except Exception:
        return 0.0


def big_blind_value(blinds: str) -> float:
    s = (blinds or "").strip()

    # "2/4 (1.20)" -> use only "2/4"
    if "(" in s:
        s = s.split("(", 1)[0].strip()

    s = s.replace("-", "/").replace("\\", "/")
    parts = [p.strip() for p in s.split("/") if p.strip()]

    if len(parts) >= 2:
        return to_number(parts[1])
    if len(parts) == 1:
        return to_number(parts[0])
    return 0.0


def players_value(players: str) -> int:
    try:
        return int(str(players or "0").split("/")[0])
    except Exception:
        return 0


def small_badge(text: str, bg: str, fg: str = "#fff") -> str:
    return (
        f'<span style="display:inline-block;'
        f'background:{bg};color:{fg};'
        f'font:700 8px Arial;line-height:1;'
        f'padding:3px 6px;border-radius:7px;'
        f'margin-left:3px;white-space:nowrap;">'
        f'{escape(text)}</span>'
    )


def render_tags(tags: str) -> str:
    result = []
    for tag in [x.strip() for x in (tags or "").split(",") if x.strip()]:
        low = tag.lower()
        if low in FEATURES:
            result.append(render_feature_icon(low))
        elif "vpip" in low:
            result.append(small_badge(tag.upper(), "#f4b62a", "#1b1b1b"))
        elif "bomb" in low:
            result.append(small_badge("BOMB", "#ff6b4a"))
        elif "clock" in low or "time" in low:
            result.append(small_badge("⏰", "#66d36e"))
        else:
            result.append(small_badge(tag, "#777777"))
    return "".join(result)


def input_style() -> str:
    return (
        "width:100%;padding:12px;margin-bottom:10px;"
        "border-radius:8px;border:none;box-sizing:border-box;"
    )


# =========================
# PUBLIC SMALL BLOCKS
# =========================

def _network_from_table(table: dict) -> str:
    network = _safe(table.get("network", table.get("platform", ""))).strip().lower()
    raw_tags = _safe(table.get("tags", "")).lower()

    if not network:
        if "pppoker" in raw_tags or "pp poker" in raw_tags:
            network = "pppoker"
        elif "pokerbros" in raw_tags or "poker bros" in raw_tags:
            network = "pokerbros"
        elif "clubgg" in raw_tags or "club gg" in raw_tags:
            network = "clubgg"
        elif "xpoker" in raw_tags or "x-poker" in raw_tags or "x poker" in raw_tags:
            network = "xpoker"
        else:
            network = "unknown"

    return re.sub(r"[^a-z0-9]", "", network)


def _network_label(network: str) -> str:
    labels = {
        "pppoker": "PP Poker",
        "pokerbros": "Poker Bros",
        "clubgg": "Club GG",
        "xpoker": "X Poker",
    }
    return labels.get(network, "")


def _network_overlay_color(network: str) -> str:
    colors = {
        "pppoker": "rgba(111, 206, 135, .18)",
        "pokerbros": "rgba(239, 176, 106, .18)",
        "clubgg": "rgba(228, 123, 133, .18)",
        "xpoker": "rgba(141, 198, 255, .18)",
    }
    return colors.get(network, "rgba(255,255,255,.10)")

def public_table_name(name, game):
    """Remove only a redundant leading game label, preserving the stored and Join names."""
    patterns = {'NLH': r'NLH(?:E)?', 'OFC': r'OFC', 'DB': r'DB'}
    if game in ('PLO4', 'PLO5', 'PLO6'):
        patterns[game] = rf'PLO[\s-]*{game[-1]}'
    text = _safe(name).strip()
    if game not in patterns:
        return text
    stripped = re.sub(rf'^{patterns[game]}(?=$|\s|[-–—:|/])\s*(?:[-–—:|/]\s*)?', '', text, count=1, flags=re.IGNORECASE)
    return stripped or '—'


def _seat_ring(players_badge: str) -> str:
    ratio = re.fullmatch(r"(\d+)\s*/\s*(\d+)", players_badge)
    occupied, capacity = map(int, ratio.groups()) if ratio else (0, 0)
    circle = '<circle cx="50" cy="50" r="41"'
    track = f'{circle} stroke="#39383a"/>'
    arc = ''
    if occupied and capacity:
        # Measure partial arcs in seats. Full rings have no dash seam at twelve o'clock.
        if occupied < capacity:
            dash = f' pathLength="{capacity}" stroke-dasharray="{occupied} {capacity}"'
        else:
            track = dash = ''
        arc = f'{circle} stroke="url(#seat-fill) #00dacd" transform="rotate(-90 50 50)"{dash}/>'
    return (f'<svg class="seat-ring" viewBox="0 0 100 100" fill="none" aria-hidden="true" '
            f'focusable="false">{track}{arc}</svg>')


def render_public_card(table: dict, show_club=False, can_join=False) -> str:
    if _game_label(table.get("game", "NLH")) == "6+":
        return ""
    if not show_club:
        # Whitelist public game metadata before rendering any HTML or data-* fields.
        table = {key: table.get(key, "") for key in ("id", "game", "blinds", "players", "seats", "tags", "network", "platform", "buyin", "currency", "usd_per_unit")}
        table.update(club="***", table_name="***", union_name="", owner_name="", owner_telegram="", affiliate_name="", affiliate_telegram="")
    if not can_join:
        table = dict(table)
        for key in ('owner_name', 'owner_telegram', 'affiliate_name', 'affiliate_telegram'):
            table[key] = ''
    name_help_attrs = 'data-name-help="Register, verify your email and phone number, and start your 14-day Free Trial to view club and table details." tabindex="0" aria-describedby="tr-name-tooltip" aria-label="Hidden name. Register, verify your email and phone number, and start your 14-day Free Trial to view club and table details."' if not show_club else ''
    join_help_attrs = '' if can_join else 'data-join-help="Verify your email and phone number, then start your 14-day Free Trial to join the club." aria-describedby="tr-name-tooltip"'
    if not can_join and friends_preview_enabled():
        join_help_attrs = 'data-join-help="Joining is temporarily unavailable." aria-describedby="tr-name-tooltip"'
    table_id = int(table.get("id", 0))
    game = _game_label(table.get("game", "NLH"))

    club_name = escape(_safe(table.get("club", "")))
    table_name = escape(_safe(table.get("table_name", table.get("club", ""))))
    union_name_raw = _safe(table.get("union_name", "")).strip()
    union_name = escape(union_name_raw if union_name_raw else "—")

    blinds = escape(_safe(table.get("blinds", "")))
    buyin = escape(minimum_buyin(table.get("buyin", "")))
    players_raw = _safe(table.get("players", "-")).strip()
    seats_raw = _safe(table.get("seats", "6")).strip()
    tags_raw = _safe(table.get("tags", ""))

    network = _network_from_table(table)
    club_identity = club_record(dict(table, network=network)) if show_club else None
    club_key = escape(club_identity["key"], quote=True) if club_identity else ""
    display_name = escape(public_table_name(table.get("table_name", table.get("club", "")), game))
    star = (f'<button type="button" class="table-star" aria-label="Add table {display_name} to Favorites" '
            f'aria-pressed="false">{icon("star")}</button>') if club_identity else ""
    platform = network if network in PLATFORMS else 'unknown'
    label = PLATFORMS.get(network, 'Other network')
    net_icon = f'<i class="platform {platform}" role="img" aria-label="{label}" title="{label}"></i>'
    if platform == 'unknown':
        net_icon = '<span class="unknown" title="Network unavailable">—</span>'

    affiliate_name = escape(normalize_affiliate_name(_safe(table.get("affiliate_name", OFFICIAL_AFFILIATE_NAME))))
    from telegram_support import contact_url
    affiliate_telegram = escape(contact_url(table_id) if affiliate_name == OFFICIAL_AFFILIATE_NAME and can_join else _safe(table.get("affiliate_telegram", "")))
    owner_name = escape(_safe(table.get("owner_name", f"{_safe(table.get('club', 'Club'))} Official")))
    owner_telegram = escape(_safe(table.get("owner_telegram", "")))

    if "/" in players_raw:
        players_badge = players_raw
    else:
        players_badge = players_raw if seats_raw == "pool" else f"{players_raw}/{seats_raw}"

    big_blind = _parse_big_blind(blinds)
    usd = usd_equivalent(table.get("blinds"), table.get("currency"), table.get("usd_per_unit"), game=game)
    usd_big_blind = usd["big_blind"] if usd else ""
    usd_label = escape(usd["label"] if usd else "USD equivalent unavailable")

    if can_join:
        join = f"""<button class="join-open-btn" data-club="{club_name}" data-table-name="{table_name}"
            data-affiliate-name="{affiliate_name}" data-affiliate-url="{affiliate_telegram}"
            data-owner-name="{owner_name}" data-owner-url="{owner_telegram}">Join</button>"""
    else:
        lock = ('disabled aria-label="Joining is temporarily unavailable"' if friends_preview_enabled()
                else 'popovertarget="guest-access" aria-label="Join locked — verify your account"')
        join = f'<button class="join-locked-btn" {lock} {join_help_attrs}>Join {icon("lock")}</button>'
    band = escape(game)
    if game in ('PLO4', 'PLO5', 'PLO6'):
        band = f'PLO<b>{game[-1]}</b>'
    amount = f'<small class="buyin" title="Minimum buy-in">Min. {buyin}</small>' if buyin else ''
    conversion = ''
    if usd:
        value = usd["label"].removeprefix("≈ ").replace(" USD", "")
        conversion = '≈ USDT ' + escape(value)
    return f"""
    <article class="table-row" data-id="{table_id}" data-game="{escape(game)}" data-tags="{escape(tags_raw)}"
      data-club="{club_name}" data-club-key="{club_key}" data-network="{escape(network)}"
      data-players="{escape(players_badge)}" data-blind="{big_blind}" data-usd-blind="{usd_big_blind}">
      <div class="game-band"><span>{band}</span></div>
      <div class="seats">{_seat_ring(players_badge)}<span>{escape(players_badge)}</span></div>
      <div class="table-meta">
        <div class="table-name" {name_help_attrs}>{display_name}</div>
        <div class="extras">{_render_tags(tags_raw)}</div>
      </div>
      <div class="stakes">
        <div class="blind-line">
          <strong>{blinds}</strong>
          <div class="currency">{currency_badge(table.get("currency"))}</div>
        </div>
        <span class="tr-usd-equivalent" hidden title="{usd_label} · Indicative 1 USDT ≈ 1 USD">{conversion}</span>
      </div>
      <div class="minimum">{amount}</div>
      <div class="network">{net_icon}</div>
      <div class="club-cell">
        <div class="club-title"><strong {name_help_attrs}>{club_name}</strong>{star}</div>
        <span class="union">{union_name}</span>
      </div>
      <div class="join-cell">{join}</div>
    </article>"""


def render_public_script():
    return r"""
    <script>
    (() => {
    const $ = (s) => document.querySelector(s);
    // Masked-name hints appear synchronously, outside cards to avoid clipping.
    const nameHint = document.getElementById('tr-name-tooltip');
    let nameHintTarget = null;
    function hideNameHint() { if (nameHint) nameHint.hidden = true; nameHintTarget = null; }
    function showNameHint(target) {
        if (!nameHint || !target) return;
        nameHintTarget = target;
        nameHint.textContent = target.dataset.nameHelp || target.dataset.joinHelp;
        nameHint.hidden = false;
        const box = target.getBoundingClientRect();
        const width = nameHint.offsetWidth, height = nameHint.offsetHeight;
        const left = Math.max(12, Math.min(innerWidth - width - 12, box.left + box.width / 2 - width / 2));
        const below = box.bottom + 8;
        const top = below + height <= innerHeight - 12 ? below : Math.max(12, box.top - height - 8);
        nameHint.style.left = left + 'px';
        nameHint.style.top = top + 'px';
    }
    document.addEventListener('pointerover', event => {
        const target = event.target.closest?.('[data-name-help], [data-join-help]');
        if (target && target !== nameHintTarget) showNameHint(target);
    });
    document.addEventListener('pointerout', event => {
        const target = event.target.closest?.('[data-name-help], [data-join-help]');
        if (target && !target.contains(event.relatedTarget)) hideNameHint();
    });
    document.addEventListener('focusin', event => {
        const target = event.target.closest?.('[data-name-help], [data-join-help]');
        if (target) showNameHint(target);
    });
    document.addEventListener('focusout', event => { if (event.target === nameHintTarget) hideNameHint(); });
    document.addEventListener('keydown', event => { if (event.key === 'Escape') hideNameHint(); });
    window.addEventListener('scroll', hideNameHint, true);
    window.addEventListener('resize', hideNameHint);

    function setJoinLink(el, url) {
        const internal = el.id === 'join-affiliate-link' && /^\/telegram\/contact(?:\/\d+)?$/.test(url);
        if (internal || /^https?:\/\//i.test(url)) {
            el.href = url;
            el.removeAttribute('aria-disabled');
        } else {
            el.removeAttribute('href');
            el.setAttribute('aria-disabled', 'true');
        }
    }

    function prepareTelegramJoinLink(url, club, tableName) {
        if (/^@[A-Za-z0-9_]{3,64}$/.test(url)) url = 'https://t.me/' + url.slice(1);
        try {
            const link = new URL(url);
            if (link.protocol !== 'https:' || link.hostname !== 't.me' || !new RegExp('^/[A-Za-z0-9_]{3,64}/?$').test(link.pathname)) return url;
            link.searchParams.delete('profile');
            link.searchParams.set('text', ['Request from TableRadar.net', 'I would like to join this club.', 'Club: ' + club, 'Table: ' + tableName].join(String.fromCharCode(10)));
            return link.href;
        } catch (e) { return url; }
    }

    function openJoinModal(btn) {
        const overlay = $("#join-modal-overlay");
        if (!overlay) return;

        const club = btn.dataset.club || "";
        const tableName = btn.dataset.tableName || "";
        const affiliateName = btn.dataset.affiliateName || "TableRadar Official";
        const affiliateUrl = btn.dataset.affiliateUrl || "";
        const ownerName = btn.dataset.ownerName || (club ? club + " Official" : "Club Official");
        const ownerUrl = btn.dataset.ownerUrl || "";

        $("#join-club-title").textContent = tableName ? (tableName + " · " + club) : club;
        const partner = $("#join-affiliate-name");
        partner.textContent = affiliateName === "TableRadar Official" ? partner.dataset.default : affiliateName;
        $("#join-owner-name").textContent = ownerName;

        setJoinLink($("#join-affiliate-link"), prepareTelegramJoinLink(affiliateUrl, club, tableName));
        setJoinLink($("#join-owner-link"), prepareTelegramJoinLink(ownerUrl, club, tableName));

        overlay.showModal();
    }

    document.addEventListener("click", event => {
        const button = event.target.closest(".join-open-btn");
        if (button) openJoinModal(button);
    });
    })();
    </script>"""


def render_public_page(tables, request=None, user=None, clubs=None):
    tables = [dict(t, network=_network_from_table(t)) for t in tables if _game_label(t.get("game")) != "6+"]
    show_club, can_join = directory_access(user), join_access(user)
    cards = "".join(render_public_card(t, show_club=show_club, can_join=can_join)
                    for t in tables if players_value(t.get("players")) > 0)
    return lobby(cards, tables, clubs or [], request, user, render_public_script())


# =========================
# ADMIN PAGE
# =========================

def render_admin_card(table: dict, csrf="") -> str:
    if _game_label(table.get("game", "NLH")) == "6+":
        return ""
    table_id = int(table.get("id", 0))
    game = _game_label(table.get("game", "NLH"))

    club_name = escape(_safe(table.get("club", "")))
    table_name = escape(_safe(table.get("table_name", table.get("club", ""))))
    union_name_raw = _safe(table.get("union_name", "")).strip()
    union_name = escape(union_name_raw if union_name_raw else "—")

    blinds = escape(_safe(table.get("blinds", "")))
    if game == "6+":
        blinds = "Ante " + blinds
    buyin = escape(minimum_buyin(table.get("buyin", "")))
    players_raw = _safe(table.get("players", "-")).strip()
    seats_raw = _safe(table.get("seats", "6")).strip()

    network = _network_from_table(table)
    network_label = _network_label(network)
    overlay_color = _network_overlay_color(network)

    affiliate_name = escape(normalize_affiliate_name(_safe(table.get("affiliate_name", OFFICIAL_AFFILIATE_NAME))))
    affiliate_telegram = escape(TELEGRAM_URL if affiliate_name == OFFICIAL_AFFILIATE_NAME else _safe(table.get("affiliate_telegram", "")))
    owner_name = escape(_safe(table.get("owner_name", f"{_safe(table.get('club', 'Club'))} Official")))
    owner_telegram = escape(_safe(table.get("owner_telegram", "")))

    if "/" in players_raw:
        players_badge = players_raw
    else:
        players_badge = players_raw if seats_raw == "pool" else f"{players_raw}/{seats_raw}"

    game_colors = {"NLH": "#00975a", "PLO4": "#1478f6", "PLO5": "#00aec8", "PLO6": "#8825ee"}
    game_color = game_colors.get(game, "#58c1d2")

    return f"""
    <div class="admin-table-card" data-game="{escape(game)}" data-club="{club_name.lower()}" style="width:760px;margin:0 0 8px 0;">

        <div class="glass-bar" style="
            border-radius:10px;
            overflow:hidden;">

            <div style="
                min-height:42px;
                display:grid;
                grid-template-columns:18px 40px 1fr 138px;
                align-items:center;">

                <div style="
                    height:100%;
                    background:{game_color};
                    color:#fff;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    writing-mode:vertical-rl;
                    transform:rotate(180deg);
                    font:700 8px Arial;
                    letter-spacing:.2px;">
                    {escape(game)}
                </div>

                <div style="
                    display:flex;
                    align-items:center;
                    justify-content:center;">
                    <div style="
                        width:30px;
                        height:30px;
                        border-radius:50%;
                        border:2px solid {game_color};
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        color:#fff;
                        font:700 10px Arial;">
                        {escape(players_badge)}
                    </div>
                </div>

                <div style="
                    position:relative;
                    display:flex;
                    flex-direction:column;
                    justify-content:center;
                    min-width:0;
                    height:100%;
                    padding:4px 0;">

                    <div style="
                        position:absolute;
                        inset:0;
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        pointer-events:none;
                        font:700 12px Arial;
                        letter-spacing:1px;
                        color:{overlay_color};
                        text-transform:uppercase;
                        user-select:none;">
                        {escape(network_label)}
                    </div>

                    <div style="position:relative;z-index:2;">
                        <div style="
                            font:700 11px Arial;
                            color:#fff;
                            line-height:1;
                            margin-bottom:2px;">
                            {table_name}
                        </div>
                        <div style="
                            font:700 9px Arial;
                            color:#f2f2f2;
                            line-height:1;">
                            {club_name} · {union_name}
                        </div>
                        <div style="
                            font:700 9px Arial;
                            color:#f2f2f2;
                            line-height:1;
                            margin-top:2px;">
                            {blinds} · {buyin}{currency_badge(table.get("currency"))}
                        </div>
                        <div class="tr-admin-features" aria-label="Table features">{_render_tags(table.get('tags', '')) or '<span class="tr-muted">No features selected</span>'}</div>
                    </div>
                </div>

                <div style="
                    padding:4px 6px;
                    box-sizing:border-box;
                    display:flex;
                    align-items:center;
                    justify-content:flex-end;
                    gap:4px;">

                    <form method="post" action="/update_players" style="display:flex;gap:4px;align-items:center;">
                        <input type="hidden" name="table_id" value="{table_id}">
                        <input name="players" value="{escape(players_raw)}" style="
                            width:54px;
                            padding:5px 6px;
                            border:none;
                            border-radius:7px;
                            font:600 10px Arial;">
                        <button type="submit" style="
                            padding:5px 8px;
                            border:none;
                            border-radius:7px;
                            background:#3498db;
                            color:#fff;
                            font:700 9px Arial;
                            cursor:pointer;">
                            Update
                        </button>
                    </form>

                    <form method="post" action="/delete">
                        <input type="hidden" name="table_id" value="{table_id}">
                        <button type="submit" style="
                            padding:5px 10px;
                            border:none;
                            border-radius:7px;
                            background:#c0392b;
                            color:#fff;
                            font:700 9px Arial;
                            cursor:pointer;">
                            Delete
                        </button>
                    </form>
                </div>
            </div>

        </div>
    </div>
    """

def render_operator_clubs(clubs):
    if clubs is None:
        return ''
    items=[]
    for club in clubs:
        name=escape(str(club.get('club_name') or 'Unnamed club'))
        application=escape(str(club.get('application') or 'Application not recorded'))
        expiry=escape(str(club.get('expires_at_display') or 'Not recorded'))
        code=escape(str(club.get('club_code') or ''))
        items.append(f'<li><strong>{name}</strong><span>{application}{" · "+escape(normalize_currency(club.get("currency"),required=False)) if club.get("currency") else ""}{" · ID: "+code if code else ""}</span><small>{escape(str(club.get('host_plan') or 'Host'))} · up to {int(club.get('table_limit') or PLANS['host_pro']['table_limit'])} active tables · Active until {expiry}</small></li>')
    body='<ul>'+''.join(items)+'</ul>' if items else '<p>No active club placements. Ask the manager before adding tables.</p>'
    return f'<aside class="tr-operator-clubs" aria-label="Active clubs to monitor"><h2>Clubs to monitor <span>{len(items)}</span></h2><p>Check and add tables only for these active club placements. The manager controls activation and renewal.</p>{body}<small>Active placement does not by itself confirm payment.</small></aside>'


def render_admin_page(tables, manager=False, workspace="tables", active_clubs=None, pending_requests=0, csrf="", error="", form_data=None, user=None):
    form_values = dict(form_data or {})
    fields = [
        ('Table name','table_name','Table name'),
        ('Union name','union_name','Union name'),
        ('Blinds','blinds','Blinds'),
        ('Minimum buy-in','buyin','Minimum amount'),
        ('Players','players','Players (ex. 4/6)'),
    ]
    options=''.join(f'<option value="{int(c["subscription_id"])}" data-union-configured="{1 if c.get("union_name") is not None else 0}" data-union-name="{escape(str(c.get("union_name") or ""),quote=True)}"{" selected" if str(c["subscription_id"]) == str(form_values.get("subscription_id", "")) else ""}>{escape(str(c["club_name"]))} · {escape(str(c["application"]))}</option>' for c in (active_clubs or []) if c.get('subscription_id'))
    entry_fields='<label class="tr-entry-field">Club name *<select name="subscription_id" required style="width:100%;min-width:0;box-sizing:border-box;padding:9px;border-radius:8px;background:#20323a;color:#e6eeeb;border:1px solid #a6cdbb38;font:600 12px Arial"><option value="">Select an active club</option>'+options+'</select></label>'
    entry_fields+=''.join(f'<label class="tr-entry-field">{escape(label)}{" *" if name!="union_name" else ""}<input name="{name}" placeholder="{escape(placeholder,quote=True)}" value="{escape(str(form_values.get(name, "")),quote=True)}"{" required" if name!="union_name" else ""} maxlength="160"></label>' for label,name,placeholder in fields)
    error_html=f'<p role="alert" style="color:#ffc1c7">{escape(error)}</p>' if error else ''
    cards = "".join(render_admin_card(t, csrf) for t in tables)
    title = "Manager workspace" if workspace == "manager" else "Table administration"
    request_count = max(0, int(pending_requests)) if manager else 0
    request_badge = (f'<span class="tr-request-count" aria-label="{request_count} pending club requests" style="display:inline-flex;align-items:center;justify-content:center;min-width:21px;height:21px;padding:0 6px;margin-left:7px;border-radius:999px;background:#b44f55;color:#fff0f0;font-size:12px;font-weight:700;line-height:1">{request_count}</span>' if request_count else '')
    staff_nav = (f'<a class="tr-button" href="/manager">Manager workspace</a><a class="tr-button" href="/manager/team">Staff access</a><a class="tr-button" href="/manager/membership-test">Test Host / Player</a><a class="tr-button" href="/admin/club-requests">Club requests{request_badge}</a><a class="tr-button" href="/admin/club-subscriptions">Club subscriptions</a>' if manager else '')
    if manager:
        staff_nav += '<a class="tr-button" href="/manager/collector">Collector sync</a>'
    staff_nav += '<a class="tr-button" href="/admin">Tables</a><a class="tr-button" href="/staff/chat">Live chat inbox<span class="tr-support-count" data-support-count hidden></span></a><a class="tr-button" href="/">View website</a><a class="tr-button" href="/logout">Sign out</a>'

    current_url = "/manager" if workspace == "manager" else "/admin"
    staff_nav = staff_nav.replace(f'href="{current_url}"', f'href="{current_url}" aria-current="page"', 1)

    return f"""
    <!doctype html><html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{title} · TableRadar</title>
        <style>
            .admin-pick-btn {{
                min-width:84px;
                height:28px;
                border:none;
                border-radius:9px;
                background:#24343b;
                color:#eef2f5;
                font:700 12px Arial;
                cursor:pointer;
                box-shadow:
                    inset 0 1px 0 rgba(255,255,255,.05),
                    0 6px 14px rgba(0,0,0,.12);
                transition:all .12s ease;
            }}

            .admin-pick-btn:hover {{
                transform:translateY(-1px);
            }}

            .admin-pick-btn.active {{
                background:#636d78;
                color:#fff;
            }}

            .admin-network-btn.network-pppoker.active {{
                background:rgba(34,68,42,.98);
                color:#f0fff3;
                border:1px solid rgba(119,226,140,.82);
            }}

            .admin-network-btn.network-pokerbros.active {{
                background:rgba(88,56,28,.98);
                color:#fff6eb;
                border:1px solid rgba(255,191,119,.82);
            }}

            .admin-network-btn.network-clubgg.active {{
                background:rgba(101,34,40,.98);
                color:#fff0f2;
                border:1px solid rgba(255,126,137,.82);
            }}

            .admin-network-btn.network-xpoker.active {{
                background:rgba(42,68,103,.98);
                color:#eef8ff;
                border:1px solid rgba(153,205,255,.82);
            }}

            .admin-tag-btn.active {{
                background:#2f8f46;
                color:#eef8f0;
            }}

            .admin-tag-btn.tr-vpip-pick {{padding:2px;min-width:70px;background:transparent;border:1px solid transparent;box-shadow:none}}
            .admin-tag-btn.tr-vpip-pick.active {{border-color:#f3dba5;background:#65522c;box-shadow:0 0 0 1px #f3dba555}}
            .admin-tag-btn.tr-feature-pick {{min-width:28px!important;width:28px;height:28px!important;padding:2px;background:transparent;border:1px solid transparent;box-shadow:none}}
            .admin-tag-btn.tr-feature-pick.active {{border-color:#c7f2dd;background:#3c6152;box-shadow:0 0 0 1px #c7f2dd55}}
            .tr-feature-pick .tr-feature-icon {{pointer-events:none}}
            .admin-tag-btn.tr-feature-with-label {{width:auto!important;padding:2px 6px;gap:5px;display:inline-flex;align-items:center;font-size:11px}}
            .tr-extra-features summary {{cursor:pointer;color:#c5ded5;font:600 11px Arial}}
            .tr-extra-features small {{display:block;font-size:10px;color:#abc1bb;margin-top:6px}}
            .tr-feature-tags>span {{flex-shrink:0}}
            .glass-bar {{
                background: linear-gradient(180deg, rgba(255,255,255,.12), rgba(255,255,255,.06));
                border: 1px solid rgba(255,255,255,.08);
                box-shadow: 0 18px 42px rgba(0,0,0,.22);
                backdrop-filter: blur(12px);
            }}
        </style>
        {render_site_theme()}
    </head>
    <body>
    {render_site_header(render_account_menu(user) if user else "")}
    <main class="tr-site-main tr-wide">
      <h1 class="tr-page-title">{title}</h1>
      <nav class="tr-workspace-nav" aria-label="Administration">{staff_nav}</nav>
      <div class="tr-staff-grid" style="
            max-width:1300px;
            margin:0 auto;
            display:grid;
            grid-template-columns:320px minmax(0,1fr);
            gap:14px;
            align-items:start;">

            <div class="glass-bar tr-add-table-panel" style="
                border-radius:14px;
                padding:12px;">


                <div style="
                    font-size:18px;
                    font-weight:800;
                    margin-bottom:3px;">
                    Add new table
                </div>

                {error_html}<form method="post" action="/add" id="admin-add-form">
                    <input type="hidden" name="csrf" value="{escape(csrf,quote=True)}">
                    <input type="hidden" name="game" id="admin-game-input" value="{escape(str(form_values.get("game", "")),quote=True)}">
                    <input type="hidden" name="tags" id="admin-tags-input" value="{escape(str(form_values.get("tags", "")),quote=True)}">

                    <div class="tr-entry-fields">{entry_fields}</div>

                    <div class="tr-entry-options">
                        <section><div style="font:700 12px Arial;margin-bottom:4px;">Tags</div>
<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 30%" aria-label="VPIP 30%">{render_vpip_badge("30")}</button>
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 35%" aria-label="VPIP 35%">{render_vpip_badge("35")}</button>
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 40%" aria-label="VPIP 40%">{render_vpip_badge("40")}</button>
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 45%" aria-label="VPIP 45%">{render_vpip_badge("45")}</button>
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 50%" aria-label="VPIP 50%">{render_vpip_badge("50")}</button>
    <button type="button" class="admin-pick-btn admin-tag-btn tr-vpip-pick" data-value="vpip 55%" aria-label="VPIP 55%">{render_vpip_badge("55")}</button>

    {feature_buttons(('bomb', 'clock'))}
    {feature_buttons(PRIMARY_FEATURES)}
</div>
<details class="tr-extra-features"><summary>More table features</summary><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:7px">{extra_vpip_buttons()}{feature_buttons((key for key in FEATURES if key not in PRIMARY_FEATURES), labels=True)}</div><small>Select only features enabled on this table. Availability varies by application.</small></details>

                        </section><section><div style="font:700 12px Arial;margin-bottom:4px;">Game format</div>
                        <div style="display:grid;grid-template-columns:repeat(2,84px);gap:6px 6px;">
                            <button type="button" class="admin-pick-btn admin-game-btn" data-value="NLH">NLH</button>
                            <button type="button" class="admin-pick-btn admin-game-btn" data-value="PLO4">PLO4</button>
                            <button type="button" class="admin-pick-btn admin-game-btn" data-value="PLO5">PLO5</button>
                            <button type="button" class="admin-pick-btn admin-game-btn" data-value="PLO6">PLO6</button>
                        </div></section>
                    </div>

                    <p id="admin-form-feedback" role="status" aria-live="polite" style="margin:6px 0 0;color:#d7c7a1;font-size:11px"></p>
                    <div class="tr-entry-submit" style="
                        margin-top:10px;
                        display:flex;
                        justify-content:space-between;
                        align-items:flex-end;
                        gap:10px;">

                        <button id="admin-add-submit" type="submit" style="
                            padding:8px 14px;
                            border:none;
                            border-radius:8px;
                            background:#2ecc71;
                            color:#fff;
                            font:700 12px Arial;
                            cursor:pointer;">
                            Add table
                        </button>

                        <div style="
                            color:#c9ced6;
                            font:600 10px Arial;
                            line-height:1.35;
                            text-align:right;
                            max-width:220px;">
                            Choose a club from Clubs to monitor.<br>Currency, application and joining contacts are filled automatically.
                        </div>
                    </div>
                </form>
            </div>

            <div class="tr-club-worklist-column">{render_operator_clubs(active_clubs)}</div>
            <div class="tr-table-list-column">
                <div class="glass-bar" style="
                    border-radius:12px;
                    padding:10px 12px;
                    margin-bottom:10px;">

                    <div style="
                        display:flex;
                        justify-content:flex-end;
                        align-items:center;
                        gap:8px;">
                        <div style="
                            font:700 11px Arial;
                            color:#d6dde4;">
                            Search club
                        </div>
                        <input id="admin-club-search" placeholder="Type club name" style="
                            width:220px;
                            box-sizing:border-box;
                            padding:8px 10px;
                            border:none;
                            border-radius:8px;
                            font:600 11px Arial;">
                    </div>
                </div>

                {cards}
            </div>
        </div>

        </main>
        {render_site_footer()}
        <script>
            (function() {{
                const gameInput = document.getElementById("admin-game-input");
                const tagsInput = document.getElementById("admin-tags-input");

                const clubSearch = document.getElementById("admin-club-search");

                const entryForm = document.getElementById("admin-add-form");
                const entrySubmit = document.getElementById("admin-add-submit");
                const feedback = document.getElementById("admin-form-feedback");
                const fieldLabels = {{subscription_id:"Club name",table_name:"Table name",blinds:"Blinds",buyin:"Minimum buy-in",players:"Players"}};
                const clubPicker=entryForm.elements.subscription_id, unionField=entryForm.elements.union_name;
                function fillClubUnion() {{
                    const selected=clubPicker.selectedOptions[0];
                    const configured=selected?.dataset.unionConfigured==="1";
                    unionField.readOnly=configured;
                    if(configured) unionField.value=selected.dataset.unionName;
                    unionField.title=configured ? "Set in Club subscriptions → Edit club details" : "Union name, if applicable";
                    validateEntry();
                }}
                clubPicker.addEventListener("change",fillClubUnion);
                function validateEntry() {{
                    const missing = Object.entries(fieldLabels).filter(([name])=>!entryForm.elements[name].value.trim()).map(([,label])=>label);
                    if (!gameInput.value) missing.push("Game format");
                    let invalid = "";
                    const buyin = entryForm.elements.buyin.value.trim();
                    const players = entryForm.elements.players.value.trim();
                    if (buyin && (!/^[0-9]{{1,10}}(?:[.,][0-9]{{1,2}})?$/.test(buyin) || Number(buyin.replace(',','.'))<=0)) invalid="Minimum buy-in: enter a positive amount.";
                    const seats = /^(\\d{{1,2}})\\s*\\/\\s*(\\d{{1,2}})$/.exec(players);
                    if (players && (!seats || +seats[1]>+seats[2] || +seats[2]<2 || +seats[2]>10)) invalid="Players: use occupied / total seats, for example 4/6.";
                    if(unionField.value.length>160) invalid="Union name: use up to 160 characters.";
                    const tooLong = Object.keys(fieldLabels).find(name=>name!=="subscription_id" && entryForm.elements[name].value.length>160);
                    if (tooLong) invalid=fieldLabels[tooLong]+": use up to 160 characters.";
                    entrySubmit.disabled=!!(missing.length || invalid);
                    feedback.textContent=missing.length ? "Please complete: "+missing.join(", ")+"." : invalid || "Ready to add this table.";
                    return !entrySubmit.disabled;
                }}
                entryForm.addEventListener("input",validateEntry);
                entryForm.addEventListener("change",validateEntry);
                entryForm.addEventListener("submit",event=>{{if(!validateEntry()) event.preventDefault();}});
                let selectedTags = tagsInput.value.split(",").filter(Boolean);
                document.querySelectorAll(".admin-game-btn").forEach(btn=>btn.classList.toggle("active",btn.dataset.value===gameInput.value));
                document.querySelectorAll(".admin-tag-btn").forEach(btn=>{{const on=selectedTags.includes(btn.dataset.value);btn.classList.toggle("active",on);btn.setAttribute("aria-pressed",String(on));}});
                fillClubUnion();

                function syncTags() {{
                    tagsInput.value = selectedTags.join(",");
                }}

                document.querySelectorAll(".admin-game-btn").forEach(btn => {{
                    btn.addEventListener("click", function() {{
                        document.querySelectorAll(".admin-game-btn").forEach(b => b.classList.remove("active"));
                        btn.classList.add("active");
                        gameInput.value = btn.dataset.value;
                        validateEntry();
                    }});
                }});

                document.querySelectorAll(".admin-tag-btn").forEach(btn => {{
                    btn.addEventListener("click", function() {{
                        const value = btn.dataset.value;
                        if (selectedTags.includes(value)) {{
                            selectedTags = selectedTags.filter(v => v !== value);
                            btn.classList.remove("active");
                        }} else {{
                            selectedTags.push(value);
                            btn.classList.add("active");
                        }}
                        btn.setAttribute("aria-pressed", String(btn.classList.contains("active")));
                        syncTags();
                    }});
                }});

                clubSearch?.addEventListener("input", function() {{
                    const q = clubSearch.value.trim().toLowerCase();
                    document.querySelectorAll(".admin-table-card").forEach(card => {{
                        const club = card.dataset.club || "";
                        card.style.display = (!q || club.includes(q)) ? "" : "none";
                    }});
                }});
            }})();
        </script>
    </body>
    </html>
    """
