"""Builds the littlewaygroup.ca site from site.json and apps.json.

Usage (from the repository folder):  python3 tools/build.py

To add an app: add an entry to apps.json (copy an existing one), run this
script, then commit and push. Every page below is regenerated each time.
"""
import datetime
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8'))
APPS = sorted(json.load(open(os.path.join(ROOT, 'apps.json'), encoding='utf-8')), key=lambda a: a['name'])
E = html.escape


def date_long(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime('%B ') + str(d.day) + d.strftime(', %Y')


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def page(title, desc, body, depth=0, wide=False):
    up = '../' * depth
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="icon" href="{up}assets/rose.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body{' class="wide"' if wide else ''}>
<nav class="top"><a class="brand" href="{up}"><img src="{up}assets/rose.svg" alt="" width="28" height="28">Little Way Group</a>
<span><a href="{up}privacy/">Privacy</a><a href="{up}support/">Support</a></span></nav>
{body}
<footer><p>© {datetime.date.today().year} {E(SITE['company'])} · {E(SITE['address'])} · <a href="mailto:{SITE['email']}">{SITE['email']}</a></p></footer>
</body>
</html>
'''


def store_links(a):
    out = []
    if a.get('play_url'):
        out.append(f'<a href="{E(a["play_url"])}">Google Play</a>')
    if a.get('app_store_url'):
        out.append(f'<a href="{E(a["app_store_url"])}">App Store</a>')
    return ' · '.join(out) if out else '<span class="soon">Coming soon</span>'


# ---------------------------------------------------------------- privacy

def custom_legal(a, kind):
    """Apps with their own server or partners (e.g. Educel) keep a hand-written
    policy in legal/<slug>/<kind>.html instead of the generated one."""
    path = os.path.join(ROOT, 'legal', a['slug'], f'{kind}.html')
    if not a.get('custom_legal') or not os.path.exists(path):
        return None
    n = E(a['name'])
    title = 'Privacy Policy' if kind == 'privacy' else 'Terms of Use'
    other = ('terms', 'Terms of Use') if kind == 'privacy' else ('privacy', 'Privacy Policy')
    body = f'''<header class="legal"><h1>{n} — {title}</h1><p>{E(SITE['company'])} · Effective {date_long(a['effective'])}</p></header>
<main class="legal">
{open(path, encoding='utf-8').read()}
<p class="note"><a href="../../{other[0]}/{a['slug']}/">{other[1]} for {n}</a></p>
</main>'''
    return page(f'{a["name"]} – {title}', f'{title} for the {a["name"]} app by {SITE["company"]}.', body, depth=2)


def privacy(a):
    custom = custom_legal(a, 'privacy')
    if custom:
        return custom
    n = E(a['name'])
    st = a.get('settings', {})
    services = []
    if a.get('ads'):
        services.append(('Google AdMob (ads)', 'IP address (used to estimate general location), interactions with ads and the app, diagnostic data, and device identifiers such as the Android advertising ID and app set ID (or Apple’s advertising identifier, if you allow it)', 'Showing ads, measuring ads, preventing fraud'))
    if a.get('analytics'):
        services.append(('Google Firebase Analytics', 'App-instance ID, advertising ID, a masked IP address used for country-level location, screens and sessions, and purchase events', 'Understanding how the app is used so we can improve it'))
    if a.get('crash_reports'):
        services.append(('Google Firebase Crashlytics', 'Crash reports: stack traces, app state and device model at the time of a crash, and an installation ID', 'Finding and fixing crashes'))
    if a.get('purchases'):
        services.append(('RevenueCat', 'Purchase history and a random app user ID (no name or payment card)', 'Unlocking what you bought and restoring purchases'))
        services.append(('Google Play / Apple App Store', 'Payment details for purchases (handled entirely by Google or Apple)', 'Processing payments'))
    short = ['You don’t create an account and we never ask for your name, email or anything you type.' if not a.get('accounts') else 'If you create an account, we keep the details you give us only to run your account.',
             f'{E(a["local_data"])} are stored on your phone.']
    if services:
        names = ', '.join(s[0] for s in services)
        short.append(f'The app uses these services, which receive some technical information described below: {E(names)}.')
    else:
        short.append('The app does not send any information to us or to other companies.')
    rows = ''.join(f'<tr><td>{E(s)}</td><td>{E(w)}</td><td>{E(y)}</td></tr>' for s, w, y in services)
    links = []
    if any(k in a and a[k] for k in ('ads', 'analytics', 'crash_reports', 'purchases')):
        links.append('<a href="https://policies.google.com/privacy">Google</a>')
    if a.get('purchases'):
        links.append('<a href="https://www.revenuecat.com/privacy">RevenueCat</a>')
        links.append('<a href="https://www.apple.com/legal/privacy/">Apple</a>')
    choices = []
    if (a.get('analytics') or a.get('crash_reports')) and st.get('usage_toggle'):
        choices.append(f'<li><strong>Usage data:</strong> turn off “{E(st["usage_toggle"])}” in Settings to stop analytics and crash reports.</li>')
    if a.get('ads'):
        if st.get('ad_choices'):
            choices.append(f'<li><strong>Ad privacy:</strong> use “{E(st["ad_choices"])}” in Settings. In regions where consent is required, the app asks before personalised ads are shown.</li>')
        choices.append('<li><strong>Advertising ID:</strong> reset or delete it in your phone’s settings (Android: Privacy → Ads; iPhone: Privacy &amp; Security → Tracking).</li>')
        if st.get('remove_ads'):
            choices.append(f'<li><strong>Remove ads:</strong> the one-time “{E(st["remove_ads"])}” purchase stops banner and between-level ads.</li>')
    reset = st.get('reset')
    choices.append(f'<li><strong>Delete your data:</strong> {"use “" + E(reset) + "” in Settings, or " if reset else ""}uninstall the app.</li>')
    age = a.get('min_age', 13)
    if age >= 13:
        children = f'{n} is intended for a general audience aged {age} and over and is not directed to children under 13.' + (' Ads in the app are limited to content rated for general audiences.' if a.get('ads') else '') + ' If you believe a child under 13 has provided personal information through the app, contact us and we will help remove it.'
    else:
        children = a.get('children_text', f'{n} is designed for families. We do not knowingly collect personal information from children.')
    body = f'''<header class="legal"><h1>{n} — Privacy Policy</h1><p>{E(SITE['company'])} · Effective {date_long(a['effective'])}</p></header>
<main class="legal">
<p>This policy explains what information the {n} app (“the app”) uses, why, and the choices you have. The app is published by {E(SITE['company'])}, {E(SITE['address'])} (“we”, “us”).</p>
<h2>The short version</h2>
<ul>{''.join(f'<li>{s}</li>' for s in short)}</ul>
<h2>Information stored on your phone</h2>
<p>{E(a['local_data'])} are saved on your device. If your phone’s backup is turned on, your phone may copy this data to your Google or Apple account so it can be restored on a new phone. We do not receive this data.</p>
''' + (f'''<h2>Information handled by services in the app</h2>
<div class="scroll"><table><tr><th>Service</th><th>What it receives</th><th>Why</th></tr>{rows}</table></div>
<p>All of this information is sent over encrypted connections. We do not sell your personal information. These companies process data under their own privacy policies: {', '.join(links)}.</p>
''' if services else '') + (f'''<h2>Reminders</h2>
<p>If you turn on reminders, the notifications are scheduled on your phone. No server is involved and no information leaves your device for them.</p>
''' if a.get('reminders') else '') + f'''<h2>Your choices</h2>
<ul>{''.join(choices)}</ul>
<h2>Children</h2>
<p>{children}</p>
<h2>Retention</h2>
<p>Data on your device stays there until you reset or uninstall the app.''' + (' Analytics, crash and advertising data are kept by the services above according to their own retention settings and policies; we keep analytics data for no longer than 14 months.' if services else '') + f'''</p>
<h2>Where information is processed</h2>
<p>Our service providers may process information in Canada, the United States and other countries, where privacy laws may differ from those where you live. We rely on these providers’ safeguards for such transfers.</p>
<h2>Your rights</h2>
<p>Depending on where you live (for example under Canada’s PIPEDA or the EU/UK GDPR), you may have the right to access, correct or delete personal information, or to object to its use. Because the app has no accounts, we usually hold no information that identifies you; contact us and we will help with any request.</p>
<h2>Changes</h2>
<p>We may update this policy as the app changes. We will post the new version here with a new effective date.</p>
<h2>Contact</h2>
<p>{E(SITE['company'])}<br>{E(SITE['address'])}<br>Email: <a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
''' + (f'<p class="note">{E(a["content_note"])}</p>' if a.get('content_note') else '') + f'''
<p class="note"><a href="../../terms/{a['slug']}/">Terms of Use for {n}</a></p>
</main>'''
    return page(f'{a["name"]} – Privacy Policy', f'Privacy policy for the {a["name"]} app by {SITE["company"]}.', body, depth=2)


# ---------------------------------------------------------------- terms

def terms(a):
    custom = custom_legal(a, 'terms')
    if custom:
        return custom
    n = E(a['name'])
    st = a.get('settings', {})
    secs = [('Using the app', 'You may use the app for your own personal, non-commercial use. Please don’t copy, resell, reverse-engineer or misuse the app.')]
    if a.get('purchases'):
        vi = E(a.get('virtual_items', 'Virtual items'))
        restore = f' Purchases can be restored with “{E(st["restore"])}” in Settings.' if st.get('restore') else ''
        secs.append(('In-app purchases', f'{vi} are virtual items with no cash value. They can’t be exchanged for money and may be lost if you reset progress or uninstall the app without a backup. Purchases are made through Google Play or the Apple App Store and are subject to their terms and refund policies.{restore}'))
    if a.get('subscription_name'):
        sn = E(a['subscription_name'])
        secs.append(('Subscriptions', f'The {sn} subscription renews automatically at the end of each period unless you cancel at least 24 hours before renewal (Google Play: Payments &amp; subscriptions; iPhone: Settings → your name → Subscriptions). Cancelling stops future charges; the current period stays active until it ends.'))
    if a.get('ads'):
        secs.append(('Ads', f'The app shows ads from Google AdMob. Rewarded videos are always optional. See our <a href="../../privacy/{a["slug"]}/">Privacy Policy</a> for how ads use data.'))
    if a.get('content_terms'):
        secs.append(('Content', E(a['content_terms'])))
    secs.append(('No warranty', f'The app is provided “as is”. To the extent the law allows, {E(SITE["company"])} is not liable for indirect or consequential losses arising from use of the app. Nothing in these terms limits rights you have under consumer protection law.'))
    secs.append(('Changes and governing law', 'We may update these terms and will post the new version here. These terms are governed by the laws of the Province of Ontario and the federal laws of Canada that apply there.'))
    secs.append(('Contact', f'Email: <a href="mailto:{SITE["email"]}">{SITE["email"]}</a>'))
    body = f'''<header class="legal"><h1>{n} — Terms of Use</h1><p>{E(SITE['company'])} · Effective {date_long(a['effective'])}</p></header>
<main class="legal">
<p>By downloading or using {n} (“the app”) you agree to these terms. The app is provided by {E(SITE['company'])}, Kitchener, Ontario, Canada.</p>
{''.join(f'<h2>{h}</h2><p>{p}</p>' for h, p in secs)}
</main>'''
    return page(f'{a["name"]} – Terms of Use', f'Terms of use for the {a["name"]} app by {SITE["company"]}.', body, depth=2)


# ---------------------------------------------------------------- home, lists, support

def app_cards(depth):
    up = '../' * depth
    return ''.join(f'''<li><h3>{E(a['name'])}</h3><p>{E(a['tagline'])}</p>
<p class="links">{store_links(a)} · <a href="{up}privacy/{a['slug']}/">Privacy</a> · <a href="{up}terms/{a['slug']}/">Terms</a></p></li>''' for a in APPS)


def home():
    body = f'''<header class="hero"><div>
<h1>Apps and games that help faith grow, a little each day</h1>
<p>{E(SITE['company'])} makes Catholic and family apps for Android and iPhone, from Bible word puzzles to prayer and learning tools. We are based in Kitchener, Ontario.</p>
<p><a class="btn" href="#apps">See our apps</a></p></div>
<img src="assets/rose.svg" alt="A red rose, after St Thérèse’s Little Way" width="260" height="260"></header>
<main>
<section id="apps"><h2>Our apps</h2><ul class="apps">{app_cards(0)}</ul></section>
<section class="two"><div><h2>Privacy first</h2><p>Our apps don’t ask you to create an account, and your progress stays on your phone. Each app has its own privacy policy listing exactly which services it uses.</p><p><a href="privacy/">All privacy policies</a></p></div>
<div><h2>Get in touch</h2><p>Questions, problems or ideas? Write to <a href="mailto:{SITE['email']}">{SITE['email']}</a>.</p><p><a href="support/">Support</a></p></div></section>
</main>'''
    return page(SITE['company'], f'{SITE["company"]} makes Catholic and family apps and games for Android and iPhone.', body, wide=True)


def privacy_index():
    rows = ''.join(f'<li><a href="{a["slug"]}/">{E(a["name"])}</a> <span class="note">· effective {date_long(a["effective"])} · <a href="../terms/{a["slug"]}/">Terms</a></span></li>' for a in APPS)
    body = f'''<header class="legal"><h1>Privacy policies</h1><p>{E(SITE['company'])}</p></header>
<main class="legal"><p>Each of our apps has its own privacy policy, describing exactly what that app uses. Choose an app:</p><ul class="list">{rows}</ul>
<p>Questions about privacy: <a href="mailto:{SITE['email']}">{SITE['email']}</a></p></main>'''
    return page(f'Privacy policies – {SITE["company"]}', f'Privacy policies for every app by {SITE["company"]}.', body, depth=1)


def support():
    body = f'''<header class="legal"><h1>Support</h1><p>{E(SITE['company'])}</p></header>
<main class="legal">
<p>Email <a href="mailto:{SITE['email']}">{SITE['email']}</a> and tell us which app you use and what happened. A screenshot helps. We try to reply within a few days.</p>
<h2>Common questions</h2>
<h3>My activation PIN doesn’t work (Educel)</h3><p>Check each character, and make sure your phone is online. Each PIN works on one phone only; if you changed or reset your phone, ask the school, centre or sponsor that gave you the PIN to have it reset.</p>
<h3>I bought something and it’s missing</h3><p>Open the app’s Settings and tap “Restore purchases”, signed in to the same Google or Apple account you bought with.</p>
<h3>How do I cancel a subscription?</h3><p>Android: Google Play → your profile → Payments &amp; subscriptions → Subscriptions. iPhone: Settings → your name → Subscriptions. Deleting the app doesn’t cancel it.</p>
<h3>I got a new phone. Will my progress move?</h3><p>Progress is saved on your phone. If your phone’s backup is turned on, it is usually restored when you set up the new phone with the same account.</p>
<h3>How do I delete my data?</h3><p>Use “Reset progress” in the app’s Settings, or uninstall the app. Our apps have no accounts, so we hold nothing else that identifies you. For anything else, email us.</p>
<h3>I found a mistake in the content</h3><p>Thank you! Email us the app name and where you saw it, and we will correct it.</p>
<h2>Our apps</h2><ul class="list">{''.join(f'<li>{E(a["name"])} · <a href="../privacy/{a["slug"]}/">Privacy</a> · <a href="../terms/{a["slug"]}/">Terms</a></li>' for a in APPS)}</ul>
</main>'''
    return page(f'Support – {SITE["company"]}', f'Help with apps by {SITE["company"]}.', body, depth=1)


def not_found():
    body = '''<header class="legal"><h1>Page not found</h1></header>
<main class="legal"><p>That page doesn’t exist. Try the <a href="/">home page</a>, <a href="/privacy/">privacy policies</a> or <a href="/support/">support</a>.</p></main>'''
    return page('Page not found', 'Page not found.', body).replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')


def main():
    write('index.html', home())
    write('privacy/index.html', privacy_index())
    write('support/index.html', support())
    write('404.html', not_found())
    for a in APPS:
        write(f'privacy/{a["slug"]}/index.html', privacy(a))
        write(f'terms/{a["slug"]}/index.html', terms(a))
    # One app-ads.txt covers every app on the AdMob account, as long as each
    # store listing names this domain as its website.
    write('app-ads.txt', f'google.com, {SITE["admob_publisher_id"]}, DIRECT, f08c47fec0942fa0\n')
    write('CNAME', SITE['domain'] + '\n')
    write('.nojekyll', '')
    print(f'Built {len(APPS)} app(s).')


if __name__ == '__main__':
    main()
