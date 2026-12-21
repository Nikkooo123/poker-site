from membership_plans import selectable, display_name, PLANS, product, product_key, host_product, host_name, host_tier
from player_access import friends_preview_enabled
from player_access import render_trial_notice, enabled as trial_enabled, remaining as trial_remaining, entitled as trial_entitled
from host_lifecycle import has_host_access, awaiting_launch
from html import escape
from social_auth_config import render_social_connections
from brand import render_site_header, render_site_theme, render_site_footer, render_host_listing_notice


def _safe(value, default=""):
    if value is None:
        return default
    return str(value)


def _person_icon(size=16):
    return f"""
    <svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="#fff1f1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M20 21a8 8 0 0 0-16 0"></path>
        <circle cx="12" cy="7" r="4"></circle>
    </svg>
    """


def _plan_label(user: dict) -> str:
    plan = _safe(user.get("plan", "inactive")).strip().lower()
    is_active = bool(user.get("is_active", False))

    if has_host_access(user):
        return "Host"
    if plan == "player" and is_active:
        return "Player"
    return "Inactive"


def _top_plan_badge(user: dict) -> str:
    label = _plan_label(user)

    if label == "Inactive":
        return """
        <span style="
            display:inline-flex;
            align-items:center;
            justify-content:center;
            min-width:110px;
            height:38px;
            padding:0 16px;
            border:1.5px solid #7c7c7c;
            border-radius:999px;
            color:#d5d5d5;
            background:rgba(70,70,70,.55);
            font:700 14px Arial;
            box-sizing:border-box;">
            Inactive
        </span>
        """

    return f"""
    <span style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        min-width:110px;
        height:38px;
        padding:0 16px;
        border:1.5px solid #3fae5a;
        border-radius:999px;
        color:#6fce87;
        background:rgba(14,33,18,.82);
        font:700 14px Arial;
        box-sizing:border-box;
        box-shadow:0 8px 18px rgba(0,0,0,.16);">
        {escape(label)}
    </span>
    """


def _current_plan_badge(user: dict) -> str:
    label = _plan_label(user)

    if label == "Inactive":
        return """
        <span style="
            display:inline-flex;
            align-items:center;
            justify-content:center;
            min-width:110px;
            height:38px;
            padding:0 16px;
            border:1.5px solid #7c7c7c;
            border-radius:999px;
            color:#d5d5d5;
            background:rgba(70,70,70,.55);
            font:700 14px Arial;
            box-sizing:border-box;">
            Inactive
        </span>
        """

    return f"""
    <span style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        min-width:110px;
        height:38px;
        padding:0 16px;
        border:1.5px solid #3fae5a;
        border-radius:999px;
        color:#6fce87;
        background:rgba(14,33,18,.82);
        font:700 14px Arial;
        box-sizing:border-box;
        box-shadow:0 8px 18px rgba(0,0,0,.16);">
        {escape(label)}
    </span>
    """


def _plans_html(user: dict) -> str:
    label = _plan_label(user)

    player_button = """
    <a href="/pay/player" style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        width:100%;
        height:48px;
        border:none;
        border-radius:10px;
        background:linear-gradient(180deg,#2f8f46,#236b34);
        color:#eef8f0;
        text-decoration:none;
        font:700 16px Arial;
        box-shadow:0 10px 20px rgba(0,0,0,.16);">
        Choose Player
    </a>
    """

    host_button = """
    <a href="/pay/host" style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        width:100%;
        height:48px;
        border:none;
        border-radius:10px;
        background:linear-gradient(180deg,#2f8f46,#236b34);
        color:#eef8f0;
        text-decoration:none;
        font:700 16px Arial;
        box-shadow:0 10px 20px rgba(0,0,0,.16);">
        Upgrade to Host
    </a>
    """

    if label == "Player":
        player_button = """
        <div style="
            display:inline-flex;
            align-items:center;
            justify-content:center;
            width:100%;
            height:48px;
            border-radius:10px;
            background:rgba(255,255,255,.08);
            color:#fff;
            font:700 16px Arial;">
            Current plan
        </div>
        """

    if label == "Host":
        host_button = """
        <div style="
            display:inline-flex;
            align-items:center;
            justify-content:center;
            width:100%;
            height:48px;
            border-radius:10px;
            background:rgba(255,255,255,.08);
            color:#fff;
            font:700 16px Arial;">
            Current plan
        </div>
        """

    return f"""
    <div style="margin-top:24px;">
        <div style="
            font:700 30px 'Trebuchet MS', Arial;
            color:#fff;
            margin-bottom:16px;
            font-style:italic;
            letter-spacing:.4px;">
            Choose your plan
        </div>

        <div style="
            display:grid;
            grid-template-columns:1fr 1fr;
            gap:22px;">

            <div style="
                background:rgba(255,255,255,.06);
                border:1px solid rgba(63,174,90,.28);
                border-radius:18px;
                padding:22px;
                box-sizing:border-box;
                box-shadow:0 18px 42px rgba(0,0,0,.22);">
                <div style="font:700 30px Arial;color:#6fce87;margin-bottom:8px;">Player</div>
                <div style="font:600 18px Arial;color:#fff;margin-bottom:14px;">See all website information</div>
                <div style="font:600 16px Arial;color:#dce4db;line-height:1.55;margin-bottom:20px;">
                    Full access to tables, filters, favorites and your personal profile.
                </div>
                {player_button}
            </div>

            <div style="
                background:rgba(255,255,255,.06);
                border:1px solid rgba(63,174,90,.38);
                border-radius:18px;
                padding:22px;
                box-sizing:border-box;
                box-shadow:0 18px 42px rgba(0,0,0,.22);">
                <div style="font:700 30px Arial;color:#6fce87;margin-bottom:8px;">Host</div>
                <div style="font:600 18px Arial;color:#fff;margin-bottom:14px;">Add one of your own clubs</div>
                <div style="font:600 16px Arial;color:#dce4db;line-height:1.55;margin-bottom:20px;">
                    Everything in Player plus the ability to add one of your own club listings to the website.
                </div>
                {host_button}
            </div>
        </div>
    </div>
    """


def render_profile_page(user: dict) -> str:
    return render_profile(user)


def render_payment_page(*args, **kwargs) -> str:
    user = args[0] if args and isinstance(args[0], dict) else {}
    candidate = str(args[1] if len(args)>1 else kwargs.get('title', 'player')).lower()
    plan = product_key(candidate) if product_key(candidate) in PLANS else 'player'
    if not selectable(plan):
        from fastapi.responses import RedirectResponse
        return RedirectResponse('/profile', status_code=303)
    spec = product(plan)
    price = '$' + spec['price']
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{plan.title()} membership · TableRadar</title>{render_site_theme()}</head>
    <body style="margin:0">{render_site_header(render_account_menu(user))}<main class="tr-site-main"><h1 class="tr-page-title">{display_name(plan)} membership.</h1><p class="tr-page-intro">{price} USD for 30 days. {'Listing and manual monitoring of one club, plus Player access.' if spec['role']=='host' else 'Table information, filters, favorites and your profile.'}</p><span class="tr-status-pill">Payment setup in progress</span>
    <div class="tr-payment-grid" style="margin:24px 0"><section class="tr-payment-choice"><h2>Crypto payment</h2><p>Choose your currency and network when crypto checkout becomes available.</p><ul><li>Bitcoin · Bitcoin</li><li>ETH · Ethereum</li><li>USDT · Ethereum (ERC-20)</li><li>USDT · TRON (TRC-20)</li><li>TRX · TRON</li></ul><button class="tr-button" disabled>Crypto checkout coming soon</button></section><section class="tr-payment-choice"><h2>Bank payment</h2><p>Bank payment details and available methods will appear here after the payment service is connected.</p><p>No bank or wallet details are collected on this page.</p><button class="tr-button" disabled>Bank payment coming soon</button></section></div>
    <p class="tr-page-intro">Payments and automatic renewal are not enabled yet. Selecting a plan does not activate or charge a subscription.</p><a class="tr-button" href="/profile">← Back to membership</a></main>{render_site_footer()}</body></html>"""


_MENU_ICONS = {
    "/profile": "M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2 M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z",
    "/manager": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    "/admin/club-requests": "M5 4h14v16H5z M9 2v4h6V2z M8 12l3 3 5-5",
    "/host": "M3 20h18 M5 16v-5h3v5z M11 16V5h3v11z M17 16V8h3v8z",
    "/about": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0Z M12 11v6 M12 7v.1",
    "/faq": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0Z M9 9a3 3 0 1 1 5 2.2c-1.5 1-2 1.4-2 2.8 M12 17v.1",
    "/terms": "M5 3h9l5 5v13H5z M14 3v6h5 M9 13h6 M9 17h4",
    "/contact": "M3 5h18v14H3z M3 6l9 7 9-7",
    "/logout": "M10 4H4v16h6 M9 12h12 M16 7l5 5-5 5",
}


def _menu_link(href, label):
    return (f'<a href="{href}"><svg aria-hidden="true" viewBox="0 0 24 24">'
            f'<path d="{_MENU_ICONS[href]}"/></svg>{label}</a>')


def render_account_menu(user, *, compact=False):
    manager = user.get("_is_manager") or user.get("staff_role") == "manager"
    links = [_menu_link("/profile", "My account")]
    if manager:
        badge = '<span class="tr-club-request-count" data-club-request-count aria-live="polite" hidden></span>'
        links.extend([_menu_link("/manager", "Manager workspace"),
                      _menu_link("/admin/club-requests", "Club requests" + badge)])
    if has_host_access(user):
        links.append(_menu_link("/host", "Host dashboard"))
    links.extend([_menu_link("/about", "About Us"), _menu_link("/faq", "FAQ"),
                  _menu_link("/terms", "Terms &amp; Conditions"), _menu_link("/contact", "Contact"),
                  _menu_link("/logout", "Sign out")])
    request_count_script = r'''<script>(function(){
const badges=document.querySelectorAll('[data-club-request-count]');if(!badges.length)return;
let busy=false,disabled=false;
async function refresh(){if(busy||disabled||document.visibilityState==='hidden')return;busy=true;try{
const response=await fetch('/manager/club-requests/count',{credentials:'same-origin',cache:'no-store'});
if(response.status===401||response.status===403){disabled=true;badges.forEach(b=>b.hidden=true);return}
if(!response.ok)return;const data=await response.json(),n=Math.max(0,Math.floor(Number(data.pending_count)||0));
badges.forEach(b=>{b.textContent=String(n);b.hidden=n===0;b.setAttribute('aria-label',n+' pending club requests')});
}catch(e){}finally{busy=false}}
refresh();setInterval(refresh,15000);document.querySelector('.tr-account')?.addEventListener('toggle',refresh);
window.addEventListener('focus',refresh);document.addEventListener('visibilitychange',refresh);
})();</script>''' if manager else ''
    email = escape(str(user.get("email") or user.get("username") or "Account"))
    name = str(user.get("username") or user.get("email") or "Account").split("@")[0].strip() or "Account"
    parts = name.replace(".", " ").replace("_", " ").split()
    initials = "".join(word[0] for word in parts[:2]).upper() or name[:1].upper()
    summary = f'<b class="avatar" aria-hidden="true">{escape(initials)}</b><span>{escape(name)}</span>'
    return f'''<details class="tr-account"><summary aria-label="Account menu">{summary}<svg aria-hidden="true" class="account-chevron" width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="m3 6 5 5 5-5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></summary><nav class="tr-account-menu" aria-label="Account"><div class="tr-menu-identity">{email}</div>{''.join(links)}</nav></details>{request_count_script}'''


"""Responsive account page, with the existing plan and payment routes."""
from html import escape
from brand import render_site_header, render_site_theme, render_site_footer, render_host_listing_notice



def render_profile(user):
    def safe(value):
        return escape(str(value if value is not None else ""))

    email = safe(user.get("email", ""))
    username = safe(user.get("username") or user.get("email") or "Player")
    registered = safe(user.get("registered_at", user.get("registered", "—")))
    active = bool(user.get("is_active", False))
    plan = str(user.get("plan", "inactive")).lower()
    current = (host_name(user) if plan == "host" else "Player") if (active or awaiting_launch(user)) and plan in ("player", "host") else "No membership"
    days = safe(user.get("days_left", 0))
    status = f"Active · {current} · {days} days remaining" if active else "No active membership — choose a plan below"
    if awaiting_launch(user):
        status = "Host payment confirmed - preparing your listing - service clock not started"
    if trial_enabled() and trial_remaining(user) and trial_entitled(user) and not active:
        current = "Player trial"
        days = str(trial_remaining(user))
        status = "Player free trial · " + days + " days remaining — full table and club access, including Join"
    initial = username[:1].upper() if username else "P"

    testing = bool(user.get("membership_test_enabled"))
    if user.get('_friends_preview'):
        status = f'Free friends preview · {current} · No payment required'
        days = 'During preview'
    can_test = bool(user.get("_can_test") or user.get("_can_enable_test"))
    csrf = safe(user.get("_csrf", ""))
    def test_form(plan, label):
        return f'<form method="post" action="/account/test-membership"><input type="hidden" name="csrf" value="{csrf}"><input type="hidden" name="plan" value="{plan}"><button class="button secondary" style="width:100%;cursor:pointer;color:inherit" type="submit">{label}</button></form>'
    test_controls = ""
    if testing and can_test:
        test_controls = '<p class="note">Private test mode. No payment, no automatic renewal. Switching starts a fresh 30-day test period; your club request stays saved.</p>' + test_form("reset", "Reset my test membership")
    elif user.get("_can_enable_test"):
        test_controls = '<p class="note">Manager-only preview. Test either membership free on your own account. No payment or renewal.</p>' + test_form("host", "Try Host free") + test_form("player", "Try Player free")
    dashboard = '<a class="button secondary" href="/host">Open Host dashboard →</a>' if has_host_access(user) else ""
    security_error = f'<p role="alert" class="tr-security-error">{safe(user.get("_security_error"))}</p>' if user.get('_security_error') else ''
    password_login = user.get("password_login_enabled", True)
    password_control = '<button type="button" id="open-password-dialog" aria-haspopup="dialog">Change Password</button>' if password_login else '<span class="tr-muted" style="font-size:12px">Provider sign-in</span>'
    social_connections = render_social_connections(user)
    open_on_error = "<script>document.getElementById('password-dialog').showModal();</script>" if security_error else ""
    security = f'''<dialog id="password-dialog" class="tr-password-dialog" aria-labelledby="password-title"><div class="tr-password-heading"><h2 id="password-title">Change password</h2><form method="dialog"><button class="tr-button" aria-label="Close password window" type="submit">×</button></form></div><p class="tr-muted">Your email stays the same: <strong>{email}</strong></p>{security_error}<form method="post" action="/account/security/password"><input type="hidden" name="csrf" value="{csrf}"><div class="tr-security-fields"><label>Current password<input type="password" name="current_password" autocomplete="current-password" maxlength="256" autofocus required></label><label>New password<input type="password" name="new_password" autocomplete="new-password" minlength="10" maxlength="256" required></label><label>Confirm new password<input type="password" name="confirm_password" autocomplete="new-password" minlength="10" maxlength="256" required></label></div><p class="note">Use at least 10 characters. After changing your password, sign in again on your devices.</p><button class="tr-button" type="submit">Save new password</button></form></dialog>{open_on_error}<script>document.getElementById('open-password-dialog').addEventListener('click',()=>document.getElementById('password-dialog').showModal());</script>'''
    if not password_login:
        security = ''


    privacy = f'''<details style="margin-top:16px;border-top:1px solid var(--line);padding-top:12px"><summary style="cursor:pointer;font-size:13px;color:var(--accent)">Privacy preferences</summary><form method="post" action="/account/privacy/activity" style="margin-top:12px"><input type="hidden" name="csrf" value="{csrf}"><label style="display:flex;gap:9px;align-items:flex-start;font-size:12px"><input type="checkbox" name="activity_statistics" value="1" {'checked' if user.get('activity_statistics_enabled') is True else ''} style="width:16px;height:16px;flex:none;margin:3px 0 0"><span>Share my approximate activity statistics with TableRadar managers.</span></label><p style="font-size:11px;color:var(--muted);margin:8px 0 12px;line-height:1.5">Optional and off by default. Includes approximate active time and the last general site section. Your choice does not affect membership. You can switch it off here at any time. Sign-in security records are kept separately.</p><button class="tr-button" type="submit" style="font-size:12px;padding:7px 12px">Save privacy preference</button> <a href="/privacy" style="font-size:12px;color:var(--accent)">Privacy Policy</a></form></details>'''

    def plan_card(key, caption, features):
        if not selectable(key):
            return ''
        spec = product(key)
        name = display_name(key)
        selected = (active or awaiting_launch(user)) and (host_product(user) if plan == 'host' else plan) == key
        action = '<span class="button current">Current plan <span>✓</span></span>' if selected else f'<a class="button {"primary" if spec["role"] == "host" else "secondary"}" href="/pay/{key}">Choose {name} <span>↗</span></a>'
        preview = friends_preview_enabled()
        if preview:
            selected = user.get('friends_preview_role') == spec['role']
            action = '<span class="button current">Selected for free preview ✓</span>' if selected else f'<form method="post" action="/account/preview-role"><input type="hidden" name="csrf" value="{csrf}"><input type="hidden" name="role" value="{spec["role"]}"><button class="button primary" type="submit">Choose {name} — free preview</button></form>'
        if can_test and not selected and not preview:
            action = test_form(key, f"Try {name} free" if not active else f"Switch to {name} — free test")
        price = '$' + spec['price'].removesuffix('.00')
        price_html = f'<div class="tr-plan-price" style="display:flex;align-items:baseline;flex-wrap:wrap;gap:8px;margin:10px 0 12px"><strong data-plan-price style="font-size:clamp(26px,2.2vw,28px);font-weight:500;line-height:1.05;letter-spacing:-.04em;font-variant-numeric:tabular-nums;color:var(--accent)">{price}</strong><span style="font-size:13px;color:var(--muted);white-space:nowrap">/ 30 days</span></div>'
        if preview:
            price_html = '<p class="tr-muted">Free during the friends preview. No payment or automatic renewal. Switch between Player and Host anytime.</p>'
        elif testing:
            price_html += '<div style="font-size:12px;line-height:1.6;color:var(--muted)"><span class="pill" style="margin-bottom:5px;font-weight:600">Free test now · No charge</span><br>Standard price shown. Applies when payments launch.</div>'
        conditions = render_host_listing_notice(spec['tier']) if spec['role'] == 'host' else ''
        return f'''<article class="plan {'selected' if selected else ''}" data-plan="{key}">
          <div class="plan-top"><span class="eyebrow">{name} membership</span>{'<span class="pill">Your plan</span>' if selected else ''}</div>
          <h3>{name}</h3>{price_html}<p>{caption}</p>
          <ul>{''.join(f'<li><span>✓</span>{item}</li>' for item in features)}</ul>{conditions}{action}</article>'''

    player = plan_card('player', 'Discover new clubs, explore more games and find your next table.', ['Full table and club information', 'Discover new clubs and game formats', 'Club contact and joining options', 'Filter games and save favorites', 'Your personal player profile'])
    host_starter = plan_card('host_starter', 'Add your own club to TableRadar and help players discover your games.', ['Everything included in Player', 'Add one club of your own to the directory', 'Showcase your club and games to players', 'Manual monitoring of up to 6 active tables', 'Host dashboard to manage your club details'])
    host_pro = plan_card('host_pro', 'Put your own club on the radar with broader coverage for a busier schedule.', ['Everything included in Player', 'Add one club of your own to the directory', 'Help more players discover your club and games', f"Manual monitoring of up to {PLANS['host_pro']['table_limit']} active tables", 'Host dashboard to manage your club details'])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1"><title>Profile · TableRadar</title>
    {render_site_theme()}</head><body>{render_site_header(render_account_menu(user))}
    <main class="tr-site-main tr-profile"><h1 class="tr-page-title">My account</h1>
    <div class="section-head"><div><h2>My profile</h2><p>Your personal account and current access.</p></div></div><div class="layout"><aside class="panel account" aria-label="Account details"><div class="identity"><div class="identity-person"><div class="avatar" aria-hidden="true">{initial}</div><div><strong>{username}</strong><small>TableRadar account</small></div></div>{password_control}</div><div class="status">● {status}</div><dl><div><dt>Email address</dt><dd>{email}</dd></div><div><dt>Member since</dt><dd>{registered}</dd></div><div><dt>Current membership</dt><dd>{current}{" · Free test" if testing and active else ""}</dd></div><div><dt>Valid until</dt><dd>{safe(user.get("plan_expires_at") or "Not recorded") if active else ("Starts when your listing is ready" if awaiting_launch(user) else "No active subscription")}</dd></div></dl>{social_connections}{privacy}<a class="back" href="/">← Back to tables</a></aside>
    <section aria-labelledby="membership"><div class="section-head"><div><h2 id="membership">Manage membership</h2><p>{"Choose Player or Host for free during the friends preview. Your paid membership stays saved." if friends_preview_enabled() else "Private preview: try any plan free. No payment or renewal." if testing else "Player access or a Host membership for your club."}</p></div></div><div class="plans">{player}{host_starter}{host_pro}</div>{render_trial_notice(user)}{test_controls}{dashboard}</section></div><p class="note">Membership details are linked to your TableRadar account.</p>{security}</main>{render_site_footer()}</body></html>'''

