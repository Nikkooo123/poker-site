from html import escape
from membership_plans import HOST_GAME_COVERAGE, PLANS, table_limit

BRAND_NAME = "TableRadar"
OFFICIAL_AFFILIATE_NAME = "TableRadar Official"
OFFICIAL_PARTNER_LABEL = "TableRadar Official Partner"
PARTNER_NOTICE = "TableRadar is responsible for the actions of its official partners."
OWNER_NOTICE = "TableRadar accepts no responsibility for direct dealings with the club owner."
BRAND_DOMAIN = "tableradar.net"

# если нужно — потом поменяешь
TELEGRAM_URL = "https://t.me/tableradar"
SUPPORT_EMAIL = f"support@{BRAND_DOMAIN}"
INFO_EMAIL = f"info@{BRAND_DOMAIN}"


def render_shared_styles():
    return ('<link rel="stylesheet" href="/assets/lobby/common.css?v=2">'
            '<link rel="stylesheet" href="/assets/lobby/chat.css?v=1">')


def render_site_theme() -> str:
    return ('<link rel="icon" href="/assets/lobby/radar-mark.svg">'
            '<meta name="theme-color" content="#0c0c0e">' + render_shared_styles() +
            '<link rel="stylesheet" href="/assets/lobby/workspaces.css?v=1">'
            '<link rel="stylesheet" href="/assets/lobby/site.css?v=2">')


DIRECTORY_ICONS = {
    'layers': '<path d="m2 7 10-6 10 6-10 6zM2 12l10 6 10-6M2 17l10 6 10-6"/>',
    'people': '<circle cx="8" cy="7" r="4"/><path d="M1 21v-3a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v3M16 5a3.5 3.5 0 1 1 0 7m1 2h1a5 5 0 0 1 5 5v2"/>',
    'star': '<path d="m12 1.4 3.3 6.9 7.6 1.1-5.5 5.3 1.3 7.6-6.7-3.6-6.7 3.6 1.3-7.6-5.5-5.3 7.6-1.1z"/>',
}
DIRECTORY_TABS = (("live", "layers", "Live tables"), ("my-clubs", "people", "My clubs"),
             ("favorites", "star", "Favorites"))


def render_site_header(account=""):
    links = "".join(f'<a href="/#{key}"><svg aria-hidden="true" viewBox="0 0 24 24">{DIRECTORY_ICONS[icon]}</svg>{title}</a>'
                    for key, icon, title in DIRECTORY_TABS)
    return (f'<header class="tr-site-header"><div class="tr-header-inner">{render_brand_logo()}'
            f'<nav class="tr-destinations" aria-label="Directory">{links}</nav>{account}</div></header>')


def render_tool_shell(title, content):
    """Lightweight manager tools keep their own scripts and local session state."""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)} · TableRadar</title>{render_site_theme()}</head><body>'
            f'{render_site_header()}<main class="tr-site-main tr-tool">'
            f'<a class="tr-button" href="/manager">← Manager workspace</a>{content}</main></body></html>')


def render_page_view_state():
    """Keep this tab expanded on refresh; reset only after leaving the page."""
    return "<script>(function(){\nconst KEY='tr-page-view-v1',page=()=>location.pathname+location.search;\nconst menu=document.querySelector('.tr-account');\nconst identity=document.body.dataset.username||menu?.querySelector('summary span')?.textContent||'guest';\nfunction read(){try{return JSON.parse(sessionStorage.getItem(KEY)||'null');}catch(e){return null;}}\nlet previous=read();\nfunction fresh(old){return old&&old.page===page()&&old.identity===identity?old:{page:page(),identity,expanded:old?15:null,menuOpen:false};}\nlet state=fresh(previous);\nfunction save(){try{sessionStorage.setItem(KEY,JSON.stringify(state));}catch(e){}}\nwindow.trPageView={get expanded(){return state.expanded;},setExpanded(value){state.expanded=value;save();}};\nif(menu){\n document.addEventListener('click',e=>{if(menu.open&&!menu.contains(e.target))menu.open=false;});\n document.addEventListener('keydown',e=>{if(menu.open&&e.key==='Escape'){menu.open=false;menu.querySelector('summary')?.focus();}});\n menu.open=state.menuOpen===true;menu.addEventListener('toggle',()=>{if(state.page===page()){state.menuOpen=menu.open;save();}});}\nsave();\ndocument.addEventListener('click',event=>{\n if(event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;\n const link=event.target.closest?.('a[href]');if(!link||link.target==='_blank'||link.hasAttribute('download'))return;\n let url;try{url=new URL(link.href,location.href);}catch(e){return;}\n if(!['http:','https:'].includes(url.protocol))return;\n if(url.origin!==location.origin||url.pathname+url.search!==page()){\n  state={page:url.origin===location.origin?url.pathname+url.search:'away',identity,expanded:15,menuOpen:false};save();\n }\n},true);\nwindow.addEventListener('pagehide',()=>{if(state.page===page()&&menu)state.menuOpen=menu.open;save();});\nwindow.addEventListener('pageshow',event=>{\n if(!event.persisted)return;\n state=fresh(read());if(menu)menu.open=state.menuOpen===true;save();\n window.dispatchEvent(new Event('tr-page-view-restored'));\n});\n})();\n</script>"


def render_site_footer() -> str:
    from support_chat_view import render_support_widget
    from staff_access import render_activity_tracker
    return f'<footer class="tr-site-footer"><span>TableRadar · Find your next table.</span><nav aria-label="Footer"><a href="/about">About Us</a><a href="/faq">FAQ</a><a href="/terms">Terms & Conditions</a><a href="/privacy">Privacy Policy</a><a href="/contact">Contact</a><a href="{escape(TELEGRAM_URL, quote=True)}" target="_blank" rel="noopener noreferrer" aria-label="TableRadar Official on Telegram">Telegram · @tableradar</a></nav></footer>' + render_page_view_state() + render_support_widget() + render_activity_tracker()


def normalize_affiliate_name(value: str) -> str:
    s = (value or "").strip()
    if not s:
        return OFFICIAL_AFFILIATE_NAME

    if s.lower() in {
        "boom247",
        "boom247 official",
        "tableradar",
        "tableradar official",
        OFFICIAL_PARTNER_LABEL.lower(),
    }:
        return OFFICIAL_AFFILIATE_NAME

    return s


def render_brand_logo(home_href: str = "/") -> str:
    return f"""
    <span class="tr-brand"><a href="{escape(home_href, quote=True)}" aria-label="TableRadar home">
      <img src="/assets/lobby/radar-mark.svg" width="42" height="42" alt="">
      <span class="tr-brand-name">Table<span>Radar</span></span>
    </a><span class="tr-brand-live">LIVE</span></span>
    """


def render_host_listing_notice(tier='pro'):
    limit = table_limit({'host_tier': tier})
    if tier == 'starter':
        extra = f'Need coverage for more than {limit} active tables? Choose <a href="/pay/host_pro" style="color:#c5eddf;text-decoration:underline">Host</a> for up to {PLANS["host_pro"]["table_limit"]} active tables.'
    else:
        extra = f'Need coverage for more than {limit} tables? Contact us in <button type="button" data-open-live-chat style="display:inline;padding:0;border:0;min-height:0;background:none;color:#c5eddf;font:inherit;text-decoration:underline;cursor:pointer">Live Chat</button> or on <a href="https://t.me/tableradar" target="_blank" rel="noopener noreferrer" style="color:#c5eddf;text-decoration:underline">Telegram @tableradar</a> to discuss additional coverage.'
    return f'<aside class="tr-host-listing-notice" aria-label="Host listing conditions" style="margin:18px 0;padding:16px 18px;border:1px solid #a8d8c466;border-left:3px solid #a8d8c4;border-radius:12px;background:#a8d8c410;font-size:13px;line-height:1.65;overflow-wrap:anywhere"><strong style="color:#d3f5e3">* Host listing conditions</strong><div style="margin-top:7px">Standard coverage includes up to <strong>{limit} active tables per club</strong>. <strong>{HOST_GAME_COVERAGE}</strong> An <strong>active table has at least one seated player</strong>; an open but empty table does not count as active. If your club has more than {limit} active tables, we prioritise tables with higher blinds and more seated players.</div><div style="margin-top:7px">{extra}</div></aside>'
