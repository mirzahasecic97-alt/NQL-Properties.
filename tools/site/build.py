"""Builds the redesigned pages. Run from the repo root:

    node tools/site/data.mjs /tmp/nql.json && python3 tools/site/build.py /tmp/nql.json

Homes come from data.js, places from lib/destinations.js, weeks from
js/upcoming-data.js. Pages that are not built here keep their own content and
only get the new header and footer (see older())."""
import json, re, sys, html, glob
from urllib.parse import quote
D=json.load(open(sys.argv[1])); HOMES=D["homes"]; PLACES=D["places"]
esc=lambda s:html.escape(html.unescape(str(s)),quote=True)
V="?v=20261228"
WAI='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M4 20l1.3-3.9A8 8 0 1 1 8.4 19.2L4 20z"/><path d="M9.5 9.2c.1-.4.3-.5.6-.5h.5c.2 0 .4.1.5.4l.6 1.4c.1.2 0 .4-.1.6l-.4.5c.5 1 1.3 1.8 2.3 2.3l.5-.4c.2-.1.4-.2.6-.1l1.4.6c.3.1.4.3.4.5v.5c0 .4-.2.6-.5.7-.7.2-1.6.1-2.7-.5a9 9 0 0 1-3.5-3.5c-.6-1.1-.7-2-.5-2.7z"/></svg>'
L='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M15 4l-8 8 8 8"/></svg>'
R=L.replace("M15 4l-8 8 8 8","M9 4l8 8-8 8")
WA="https://wa.me/3548572319"
NAV=[("Destinations","/destinations"),("Residences","/properties"),("Experiences","/experiences"),("Services","/services"),("About","/about"),("Contact","/contact")]

def header(here="",over=False):
    link=lambda c="":"".join(f'<a href="{u}"{" aria-current=page" if u==here else ""}>{t}</a>' for t,u in NAV)
    c="white" if over else "ink"
    return f'''<header class="q-head{' q-over' if over else ''}"><div class="q-bar">
<a class="q-logo" href="/" aria-label="NQL Group, front page">NQL Group</a>
<nav class="q-links" aria-label="Main">{link()}</nav>
<div class="q-right"><a class="q-wa" href="{WA}" target="_blank" rel="noopener">{WAI}<span>WhatsApp</span></a><a class="q-login" href="/crm">Login</a><button class="q-menu" data-menu aria-label="Open the menu"><i></i><i></i></button></div>
</div></header>
<div class="q-sheet" role="dialog" aria-label="Menu" inert><div class="q-bar"><a class="q-logo" href="/">NQL Group</a><button class="q-menu" data-menu aria-label="Close the menu"><i></i><i></i></button></div>
<nav class="q-big" aria-label="Menu">{link()}</nav>
<div class="q-small"><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a href="mailto:info@nqlgroup.com">info@nqlgroup.com</a><a href="https://www.instagram.com/nqlgroup" target="_blank" rel="noopener">Instagram</a><a href="/winter">Winter</a><a href="/sell">Sell your property</a><a href="/crm">Login</a></div></div>'''

def hid(form,subject,**kw):
    o=f'<input type="hidden" name="_form" value="{form}"><input type="hidden" name="_next" value="/success"><input type="hidden" name="_subject" value="{esc(subject)}"><input class="q-trap" type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">'
    return o+"".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k,v in kw.items())

def footer(note=True):
    col=lambda t,ls:f'<div><b>{t}</b>'+"".join(f'<a href="{u}">{n}</a>' for n,u in ls)+'</div>'
    n=f'''<form class="q-note" method="POST" action="/api/lead">{hid("xjybjroq","New footer enquiry - NQL Group")}
<div class="q-two"><input name="first_name" required placeholder="Name" aria-label="Name" autocomplete="given-name"><input name="last_name" placeholder="Surname" aria-label="Surname" autocomplete="family-name"></div>
<input type="email" name="email" required placeholder="Email" aria-label="Email" autocomplete="email"><textarea name="message" required rows="2" placeholder="Message" aria-label="Message"></textarea><button type="submit">Send</button></form>'''
    return f'''<footer class="q-foot"><div class="q-ftop"><div><img class="q-mark" src="/gallery/swirl-white.png" alt="NQL Group" width="1383" height="707" loading="lazy"><h2>Write to us.<br>We'll take care of it.</h2><div class="q-fcontact"><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a href="mailto:info@nqlgroup.com">info@nqlgroup.com</a><a href="https://www.instagram.com/nqlgroup" target="_blank" rel="noopener">Instagram</a></div><p style="margin:18px 0 0;max-width:32em">We speak English, Norwegian, Swedish, Danish, Icelandic and Dutch. Write in any of them.</p></div>{n if note else ""}</div>
<div class="q-cols">{col("Destinations",[(r,"/destinations#"+slug(r)) for r in REG]+[("All 148 places","/destinations")])}{col("Residences",[("Homes for sale","/properties"),("Investment opportunities","/investment-projects"),("Sell your property","/sell"),("How to buy","/how-to-buy")])}{col("Rentals",[("Villas","/destinations"),("Winter in the mountains","/winter"),("Yachts","/contact?about=yachts"),("Private jets","/private-jets")])}{col("Company",[("Experiences","/experiences"),("Services","/services"),("About","/about"),("Contact","/contact"),("Login","/crm")])}</div>
<div class="q-end"><span>© 2026 NQL Group</span><span><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/privacy#cookies">Cookies</a></span></div></footer>'''
REG=["USA & Canada","Caribbean","Europe","Latin America","Asia, Africa & Oceania","Private Islands"]
slug=lambda s:re.sub(r"[^a-z]+","-",s.lower()).strip("-")

def page(path,title,desc,body,over=False,img="/images/hero-home.jpg",js=(),head="",main=""):
    url="https://www.nqlgroup.com/"+("" if path=="index" else path)
    s="".join(f'<script src="{j}{V}" defer></script>' for j in js)
    t=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="facebook-domain-verification" content="gfreepi2uck427roj4mk2tmgsuizjr">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="NQL Group"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="https://www.nqlgroup.com{img}"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#072722' if over else '#ffffff'}">
<link rel="icon" type="image/svg+xml" href="/icon.svg"><link rel="apple-touch-icon" href="/touch.png">
<link rel="preload" href="/fonts/newsreader-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/shell.css{V}"><link rel="stylesheet" href="/css/nql.css{V}">
{head}<script src="/js/consent-pixel.js" defer></script><script src="/js/phone.js" defer></script><script src="/js/source.js" defer></script>{s}<script src="/js/site.js{V}" defer></script><script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{header("/"+path,over)}
<main{main}>
{body}
</main>
{footer()}
<a class="wabtn" href="{WA}" target="_blank" rel="noopener" aria-label="Message us on WhatsApp">{WAI}</a>
</body>
</html>
'''
    open(path+".html","w").write(t)

def pic(n,alt,eager=False,cls="pic",sizes="(min-width:760px) 50vw, 100vw"):
    return f'<div class="{cls}"><img src="/media/{n}.webp" srcset="/media/{n}-s.webp 760w, /media/{n}.webp 1600w" sizes="{sizes}" alt="{esc(alt)}"{" fetchpriority=high" if eager else " loading=lazy"} decoding="async"></div>'
def film(n,alt,cls="pic",k="t"):
    return f'<div class="{cls}"><img src="/media/film/{n}-{k}.webp" alt="{esc(alt)}" loading="lazy"><video data-film="/media/film/{n}-{k}.mp4" muted playsinline preload="none" poster="/media/film/{n}-{k}.webp" aria-hidden="true" tabindex="-1"></video></div>'
ask=lambda t:"/contact?about="+quote("Experience - "+t)
place=lambda p,a="rent":f"/contact?about={a}&amp;place="+quote(p)
OK='<label class="ok"><input type="checkbox" name="privacy_agreement" value="yes" required><span>I agree that NQL Group keeps my details to answer this. <a href="/privacy">Privacy policy</a></span></label>'
NL='<label class="ok"><input type="checkbox" name="newsletter_opt_in"><span>Also send me new properties by email.</span></label>'
def fld(n,l,typ="text",req=False,ac="",x=""):
    return f'<label>{l}{" *" if req else ""}<input type="{typ}" name="{n}"{" required" if req else ""}{f" autocomplete={ac}" if ac else ""} {x}></label>'
WHO=fld("first_name","Name",req=True,ac="given-name")+fld("last_name","Surname",ac="family-name")+fld("email","Email","email",True,"email")+fld("phone","Phone","tel",ac="tel")
EX=[("Private jet","a private jet"),("Private chef","a chef"),("Yacht or boat","a boat"),("Car and chauffeur","a car and driver"),("Staff for the house","staff for the house"),("Dining and nights out","the tables and the nights out"),("Helicopter","a helicopter"),("Wellness","a masseuse on the terrace"),("A celebration","a celebration"),("Private visits","private visits")]
CHIPS="".join(f'<label><input type="checkbox" name="extras" value="{v}" data-say="{s}"><span>{v}</span></label>' for v,s in EX)
def news(dark=False):
    return f'''<section class="sec tight"><h2>Hear about houses before they are listed.</h2><p class="lead soft">Most of what we place is sold quietly, before it is advertised anywhere. Leave your email and we send the ones worth knowing about.</p>
<form class="sign f" method="POST" action="/api/lead" style="margin-top:28px;max-width:640px">{hid("listings","New newsletter signup - NQL Group")}{fld("email","Email","email",True,"email")}<label class="ok"><input type="checkbox" name="privacy_agreement" required><span>Yes, send me off market properties by email. <a href="/privacy">Privacy policy</a></span></label><div><button class="btn line" type="submit">Subscribe</button></div></form></section>'''

# ---------------------------------------------------------------- homes
num=lambda s:re.sub(r"\.(\d{3})(?!\d)(?! ?Ha)",r",\1",html.unescape(s))
def loc(h):
    p=[x.strip() for x in html.unescape(h["location"]).split(",")]
    if p[0]=="Vasanello": return "Vasanello","Lazio"
    return p[-1],p[0]
for h in HOMES:
    h["town"],h["region"]=loc(h); h["title"]=html.unescape(h["title"]); pr=re.sub(r"\D","",h["price"]); h["num"]=int(pr) if pr else 0
    h["pr"]=f"€{h['num']:,}" if h["num"] else "Price on request"; h["m2"]=num(h["sqm"]).strip(" ,"); h["ha"]=num(h["land"]).strip(" ,").replace("Ha","ha")
    h["url"]="/property-"+h["slug"]
BY={h["id"]:h for h in HOMES}
# Homes with a prospectus to download, by page name
PROSPECTUS={"property-elegant-italian-villa-with-pool-guest-apartment":'<p style="margin-top:32px"><a class="btn" href="/docs/vasanello-prospectus-en.pdf" download>Download the prospectus</a></p><p class="soft" style="margin-top:14px;font-size:16px">Also in <a href="/docs/vasanello-prospectus-no.pdf" download>Norsk</a> and <a href="/docs/vasanello-prospectus-it.pdf" download>Italiano</a>. <a href="/vasanello">See the full sale page</a></p>'}
def card(h,i=0,title=None):
    return f'''<a class="home" href="{h['url']}" data-i="{i}" data-region="{h['region']}" data-type="{esc(h['type'])}" data-price="{h['num'] or ''}">{pic("h-"+h["id"],h["title"]+" in "+h["town"])}<h3>{esc(title or h["title"])}</h3><p>{esc(h["town"])}, {h["region"]}</p><p class="pr">{h["pr"]}</p></a>'''

def homepage(h,nxt):
    ps=h["description"]
    ps=re.sub(r'<p>\s*"([^"<]*)"\s*</p>',r"<p>\1</p>",ps,count=1)
    fs=[num(x) if not re.search(r"\d\.\d{3}\b",x) else num(x) for x in h["features"]]; feats=[];near=[];i=0
    while i<len(fs):
        if i+1<len(fs) and re.match(r"^[\d.,]+ ?(km|m|min|h)\b",fs[i+1]) and "²" not in fs[i+1]: near.append((fs[i],fs[i+1])); i+=2
        else: feats.append(fs[i]); i+=1
    fact=lambda t,v:f"<div><dt>{t}</dt><dd>{esc(v)}</dd></div>" if v else ""
    gal="".join(f'<img src="/{g}" alt="{esc(h["title"])}, picture {k+1}" loading="lazy" width="1600" height="1067">' for k,g in enumerate(h["gallery"]))
    vid=""
    m=re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{6,})",h.get("videoUrl") or "")
    if m: vid=f'<iframe class="vid" src="https://www.youtube-nocookie.com/embed/{m[1]}" title="Film of the house" loading="lazy" allowfullscreen></iframe>'
    d=re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",html.unescape(h["description"]))).strip().strip('"').replace('."','.')
    desc=f'{html.unescape(h["type"])} in {h["town"]}, {h["region"]}. {h["beds"]} bedrooms, {h["m2"]}. {h["pr"]}. {d}'[:290].rsplit(" ",1)[0]
    body=f'''<div class="full">{pic("h-"+h["id"],h["title"],True,"",'100vw').replace('<div class="">','').replace('</div>','')}</div>
<header class="phead" style="padding-bottom:36px"><p class="soft">{esc(h["town"])}, {h["region"]}</p><h1 style="margin-top:10px;font-size:clamp(38px,6vw,80px);max-width:15em">{esc(h["title"])}</h1></header>
<dl class="facts">{fact("Price",h["pr"])}{fact("Bedrooms",h["beds"])}{fact("Bathrooms",h["baths"])}{fact("House",h["m2"])}{fact("Land" if "terrace" not in h["ha"] else "Outside",h["ha"])}{fact("Kind",html.unescape(h["type"]))}</dl>
<section class="sec pair" style="align-items:start"><div class="prose">{ps}{vid}</div><div class="stick"><h3>What it has</h3><ul class="flist">{"".join(f"<li>{esc(x)}</li>" for x in feats)}</ul>{PROSPECTUS.get(h["url"].rsplit("/",1)[-1],"")}</div></section>
<section data-strip aria-label="Pictures"><div class="strip" tabindex="0">{gal}</div><div class="sbar"><span data-n class="soft"></span><span><button data-go="-1" aria-label="Previous picture">{L}</button><button data-go="1" aria-label="Next picture">{R}</button></span></div></section>
<section class="sec pair" style="align-items:start"><div>{"<h2>How far to things</h2><ul class=flist>"+"".join(f"<li>{esc(a)}<span>{esc(b)}</span></li>" for a,b in near)+"</ul>" if near else f"<h2>{esc(h['town'])}, {h['region']}</h2>"}<p style="margin-top:26px"><a class="more" href="https://www.google.com/maps/search/?api=1&amp;query={quote(h["town"].replace("near ","")+", "+h["region"]+", Italy")}" target="_blank" rel="noopener">See {esc(h["town"].replace("near ",""))} on the map</a></p></div>
<div><h2>Ask about this house</h2><p class="lead soft">We act for you, not the seller. We tell you what the pictures do not show.</p>
<form class="sign f g2" id="ask" method="POST" action="/api/lead" style="margin-top:28px">{hid("mwleabqa","New property enquiry - NQL Group",property_name=h["title"],location_detail=html.unescape(h["location"]))}{WHO}<label class="all">Message *<textarea name="message" required rows="3">I am interested in {esc(h["title"])}. </textarea></label><div class="all f">{NL}{OK}</div><div class="all row" style="margin:0"><button class="btn" type="submit">Send</button><a class="more" href="{WA}?text={quote("Hello NQL, I am interested in "+h["title"]+" in "+h["town"]+".")}" target="_blank" rel="noopener">Or on WhatsApp</a></div></form></div></section>
<section class="sec tight"><h2>Also for sale</h2><div class="house even" style="margin-top:40px">{"".join(card(x) for x in nxt)}</div></section>
<dialog class="zoom" aria-label="Picture"><img alt=""><button aria-label="Close">×</button></dialog>'''
    page("property-"+h["slug"],f'{h["title"]} | {h["town"]}, {h["region"]} | NQL Group',desc,body,img="/"+h["mainImg"],main=' class="onehome"')

# ---------------------------------------------------------------- places
def names(top=()):
    o=[]
    for p in sorted(PLACES,key=lambda p:p["label"].split(", ")[-1] if not p["label"].endswith("Islands") else p["label"]):
        n,_,rest=p["place"].partition(", ")
        n=n or p["place"]
        sm=rest or ("" if p["country"] in (None,n) else p["country"])
        o.append((n,f'<li data-r="{esc(p["region"])}"{" data-top" if p["place"] in top else ""}><a href="{place(p["place"])}">{esc(n)}<small>{esc(sm)}</small></a></li>'))
    return "".join(x for _,x in sorted(o,key=lambda x:x[0]))
NONE='<p class="none lead" hidden>Not on the list, and that is fine. <a href="/contact?about=rent">Ask us for <b></b></a></p>'
def regs(): return '<div class="regs">'+"".join(f'<button type="button" data-reg="{esc(r)}" data-slug="{slug(r)}" aria-pressed="false">{esc(r)}</button>' for r in REG)+'</div>'
TOP=["St. Barth, France","Aspen, Colorado","Ibiza, Spain","Lake Como, Italy","Maldives","St. Moritz, Switzerland","Malibu, California","Mykonos, Greece","Dubai, United Arab Emirates","Marbella, Spain","Hamptons, New York","Courchevel, France"]
miss=[t for t in TOP if t not in [p["place"] for p in PLACES]]; assert not miss,(miss,[p["place"] for p in PLACES])

opts=lambda:"".join(f'<optgroup label="{esc(r)}">'+"".join(f'<option value="{esc(p["place"])}" data-say="{esc(p["place"].split(", ")[0])}">{esc(p["place"])}</option>' for p in PLACES if p["region"]==r)+"</optgroup>" for r in REG)
WORDS=["","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve"]
people="".join(f'<option value="{i}"{" selected" if i==8 else ""} data-say="{(WORDS[i] if i<13 else i)} {"person" if i==1 else "people"}">{i}</option>' for i in list(range(1,21))+[25,30,40])
LETTER=f'''<section class="sec" id="ask"><h2 style="max-width:12em">Send it as a letter.</h2><p class="lead soft">Tap the green words to change them. We come back the same day with houses and prices.</p>
<form id="letter" class="letter" method="POST" action="/api/lead" style="margin-top:44px">{hid("mkjwkbzq","New rental enquiry - NQL Group",enquiry_type="Rental enquiry",purpose="Rent",project_interest="Year dial",location_detail="",message="")}
<p class="say">Dear NQL, we are <label class="pick"><b style="font-weight:inherit">eight people</b><select name="adults" aria-label="How many people">{people}</select></label> and would like <label class="pick"><b style="font-weight:inherit">a villa</b><select name="kind" aria-label="What you would like"><option>a villa</option><option>a chalet</option><option>a yacht</option><option>a villa and a yacht</option><option>a whole estate</option></select></label> in <label class="pick"><b style="font-weight:inherit">St. Barth</b><select name="place" aria-label="Where"><option value="" data-say="a place you suggest">You suggest</option>{opts()}</select></label> from <label class="pick"><b style="font-weight:inherit">the first day</b><input type="date" name="arrival" aria-label="Arrival"></label> to <label class="pick"><b style="font-weight:inherit">the last</b><input type="date" name="departure" aria-label="Departure"></label>.<span data-also></span></p>
<fieldset class="chips"><legend class="soft" style="margin-bottom:14px;padding:0">Shall we arrange any of these too?</legend>{CHIPS}</fieldset>
<div class="row" style="margin:0"><a class="btn" data-wa href="{WA}" target="_blank" rel="noopener">Send it on WhatsApp</a></div>
<div class="sign"><p class="lead" style="margin:0">Or leave your email and we write back.</p><div class="f g2">{WHO}</div>{OK}<div><button class="btn line" type="submit">Send by email</button></div></div></form></section>'''

DAYS=[("wake","On the water","A day boat or a crewed week.","The Mediterranean"),("ski","On the slopes","Guides, passes, the long lunch.","Ski, the Alps"),("toast","At the table","The tables that are hard to get.","The table"),("golf","On the course","Tee times and a house nearby.","Golf"),("dunes","In the desert","Out before the heat, back for the pool.","Dubai"),("pool","At the house","A masseuse on the terrace.","Wellness"),("door","On the road","A driver for the nights.","On the road"),("yacht","Out at sea","A crew, and nowhere to be.","On the water")]
def daysrail(): return '<div class="rail">'+"".join(f'<a href="{ask(t)}">{film(n,a)}<h3>{a}</h3><p>{b}</p></a>' for n,a,b,t in DAYS)+'</div>'
WAYS=[("Rent","Villas in 148 places, and the yacht to go with one.","/destinations"),("Buy","A home to own, found through people we trust.","/properties"),("Invest","Projects with the numbers laid out plainly.","/investment-projects"),("Sell","We film it, market it and find the buyer.","/sell"),("Experience","Dining, nights, wellness and anything else, arranged.","/experiences")]
PROM=[("We answer.","Every message gets a reply the same day, in your language."),("We act only for you.","No listings, no seller's side. Our advice is the advice we would give family."),("Clear terms, no surprises.","You know what things cost and when, before anything is signed."),("Discretion.","Your plans, your budget and your name stay between us.")]
four=lambda l,c="":f'<div class="four {c}">'+"".join(f'<div><h3>{a}</h3><p class="soft">{b}</p></div>' for a,b in l)+'</div>'

# ================================================================ pages
page("index","NQL Group | Villas, yachts, homes and the days around them","NQL Group arranges homes, villas, superyachts, private jets and experiences for clients around the world. One contact, from the first enquiry to the day you arrive.",f'''
<section class="film"><img src="/images/hero-first-frame.jpg" alt="" fetchpriority="high"><video data-hero muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>
<div class="over"><img class="mark" src="/gallery/swirl-white.png" alt="" width="1383" height="707"><h1>Ultra-luxury super-home chartering and hospitality for high-net-worth travelers.</h1><a class="btn clear" href="/services">Explore our services</a></div></section>
<section class="sec"><h2 style="max-width:15em">The home, the season, and the evenings you will talk about for years.</h2><p class="lead soft">We find the home, we rent the villa or the yacht, and we arrange the days in between. We look after you from the first message to the day you leave.</p></section>
<section class="year" aria-label="Where to be this year"><div class="shots"><img class="on" src="/media/film/ski-t.webp" alt="" loading="lazy"></div>
<div class="ytext"><h2><span>Where to be in</span><span data-month>December.</span></h2><p class="ev" aria-live="polite">Where to be next</p><p class="pl">We find the villa, the yacht and the people around it. One team, acting only for you.</p><a class="btn white" href="#ask" data-ask>Ask for this week</a></div>
<div class="dial" role="slider" tabindex="0" aria-label="Turn the year" aria-valuemin="0" aria-valuemax="364" aria-valuenow="0"></div><div class="hand"></div>
<div class="turn"><button data-step="-1" aria-label="Previous week on the calendar">{L}</button><output></output><button data-step="1" aria-label="Next week on the calendar">{R}</button></div></section>
{LETTER}
<section style="padding-bottom:clamp(80px,12vw,168px)"><div style="padding:0 var(--pad)"><h2>The days in between.</h2><p class="lead soft">We do not sell packages. We ask what you have in mind, and then we make the calls.</p></div>{daysrail()}</section>
<section class="full">{pic("amalfi","A terrace above the sea on the Amalfi Coast at sunset",cls="",sizes="100vw").replace('<div class="">','').replace('</div>','')}</section>
<section class="sec"><h2>Or keep the key.</h2><p class="lead soft">{len(HOMES)} homes in Italy we can open for you now, from €590,000 to €8.7 million. The best ones never reach a listings page, so tell us what you are looking for.</p>
<div class="house mix" style="margin-top:clamp(40px,6vw,80px)">{"".join(card(BY[i]) for i in ["5","24","4","10","18"])}</div><div class="row" style="margin-top:56px"><a class="btn" href="/properties">See all {len(HOMES)} homes</a><a class="more" href="/how-to-buy">How buying abroad works</a></div></section>
<section class="sec dark" data-find="few"><h2>148 places. Name yours.</h2><div class="find"><input type="search" aria-label="Search for a place" placeholder="St. Barth" autocomplete="off" enterkeyhint="search"></div><div class="regs">{"".join(f'<a href="/destinations#{slug(r)}">{esc(r)}</a>' for r in REG)}</div><ul class="names">{names(TOP)}</ul>{NONE}<div class="row"><a class="btn" href="/destinations">See every place</a></div></section>
<section class="sec"><h2>Five ways we help.</h2><ul class="ways">{"".join(f'<li><a href="{u}"><b>{a}</b><span>{b}</span></a></li>' for a,b,u in WAYS)}</ul></section>
<section class="full">{pic("cove","Houses above a green cove with boats at anchor",cls="",sizes="100vw").replace('<div class="">','').replace('</div>','')}</section>
<section class="sec"><h2 style="max-width:14em">Like being looked after by a friend who happens to know everyone.</h2>{four(PROM)}<p style="margin-top:40px"><a class="more" href="/about">Who we are</a></p></section>
{news()}''',over=True,js=("/js/upcoming-data.js","/js/dial.js"))

page("destinations","Destinations | NQL Group","Villas to rent and homes to buy in 148 places across six regions. Choose the place, tell us your dates.",f'''
<section class="sec" data-find="all" style="padding-top:clamp(48px,7vw,96px)"><h1>Where would you like to be?</h1><p class="lead soft">We work where we have people we trust: the agents, owners and families who open doors that never reach a listings page. Choose the place, tell us your dates, and we come back with what is available.</p>
<div class="find"><input type="search" aria-label="Search for a place" placeholder="Type a place" autocomplete="off" enterkeyhint="search"></div>{regs()}<ul class="names">{names()}</ul>{NONE}</section>
<section class="sec tight"><h2>Five to start with.</h2><div class="house mix" style="margin-top:48px">{"".join(f'<a class="home" href="{place(p)}">{pic(n,a)}<h3>{t}</h3><p>{b}</p></a>' for n,a,t,b,p in [("d-ibiza","Es Vedrà seen from the Ibiza coast","Ibiza","The islands before August, quieter and better.","Ibiza, Spain"),("como","A villa on the shore of Lake Como","Lake Como","Shows in Milan, nights on the lake.","Lake Como, Italy"),("d-tuscany","Sunset over a cypress road in Tuscany","Tuscany","Where most of our homes for sale are.","Tuscany, Italy"),("marbella-pool","A pool above the sea near Marbella","Marbella","The first Mediterranean week of the year.","Marbella, Spain"),("stmoritz","A sunny terrace in the snow above St. Moritz","St. Moritz","Polo and racing on a frozen lake.","St. Moritz, Switzerland")])}</div></section>''',img="/images/destinations/ibiza.jpg")
s=open("destinations.html").read().replace("Five to start with.","Five to start with."); open("destinations.html","w").write(s)

regions=sorted({h["region"] for h in HOMES}); types=sorted({html.unescape(h["type"]) for h in HOMES})
sel=lambda n,l,o:f'<label class="fl">{l}<select data-by="{n}">'+"".join(f'<option value="{v}">{t}</option>' for v,t in o)+'</select></label>'
page("properties","Homes for sale in Italy | NQL Group",f"{len(HOMES)} villas, farmhouses, castles and vineyards for sale in Italy, and over 1,000 more off market. We act for the buyer.",f'''
<header class="phead"><h1>Homes for sale.</h1><p class="lead soft">A preview of what we can reach in Italy. Tell us what you are looking for and we open the doors that never reach a listings page.</p></header>
<div class="bar f">{sel("region","Where",[("","All of Italy")]+[(r,r) for r in regions])}{sel("type","Kind",[("","Every kind")]+[(esc(t),esc(t)) for t in types])}{sel("max","Price up to",[("","Any price"),("1500000","€1.5 million"),("2000000","€2 million"),("3000000","€3 million"),("5000000","€5 million")])}{sel("sort","Order",[("","As we show them"),("up","Lowest price first"),("down","Highest price first")])}</div>
<p class="count" data-count aria-live="polite">{len(HOMES)} homes</p><p class="count lead" data-nohome hidden>Nothing here fits, but we can reach over 1,000 homes that are not listed. <a href="/contact?about=buy">Tell us what you want</a>.</p>
<section class="sec tight"><div class="house even" data-homes>{"".join(card(h,i) for i,h in enumerate(HOMES))}</div></section>
<section class="sec dark"><h2>Over 1,000 more, off market.</h2><p class="lead soft">Most of what we place is sold quietly, before it is advertised anywhere.</p><div class="row"><a class="btn" href="/contact?about=buy">Tell us what you want</a></div></section>
<section class="sec pair"><div>{pic("palazzo","A salon with a chandelier and tall windows")}</div><div><h2>Buying abroad, step by step.</h2><p class="lead soft">The steps differ from country to country. We connect you with trusted local people and stay with you from the first call to the keys.</p><div class="row"><a class="btn line" href="/how-to-buy">Read the guide</a><a class="more" href="/investment-projects">Investment opportunities</a><a class="more" href="/sell">Sell your property</a></div></div></section>{news()}''',img="/images/prop10-main.jpg")
for i,h in enumerate(HOMES):
    same=[x for x in HOMES if x is not h and x["region"]==h["region"]]; rest=[x for x in HOMES if x is not h and x not in same]
    k=[HOMES.index(x) for x in same]; same=[x for x in same if HOMES.index(x)>i]+[x for x in same if HOMES.index(x)<i]
    homepage(h,(same+rest)[:3])

EV=json.load(open("data/events.json")); EV=EV if isinstance(EV,list) else EV.get("events",[])
THEMES=[("skirun","Two skiers on a sunny slope","Ski, North America","Ski, North America"),("glacier","A long table in the snow under the peaks","Ski, the Alps","Ski, the Alps"),("ferretti","A yacht seen from above","The Mediterranean","The Mediterranean"),("palm911","A green Porsche with golf bags on the roof","Golf","Golf"),("dive","A swimmer diving from a wooden boat","On the water","On the water"),("race","The grandstand at a race in Abu Dhabi","Race weekends","Race weekends"),("table","A set table in front of a lit bar","The table","The table"),("polo911","A silver Porsche by the mountains","On the road","On the road"),("jetwagon","A jet and a car on a snowy runway","In the air","In the air"),("h-23","A vineyard on the Tuscan coast","Wine country","Wine country"),("palazzo","A salon with a chandelier","Behind closed doors","Behind closed doors"),("sundeck","Sun beds on the bow of a yacht","The Caribbean","The Caribbean")]
page("experiences","Experiences | NQL Group","Dining, nights, snow, sea and race weekends, arranged around the house. Tell us what you have in mind and we make the calls.",f'''
<header class="phead"><h1>The days in between.</h1><p class="lead soft">The house is the beginning. What we do with the days around it is the reason people come back to us. We do not sell packages. We ask what you have in mind, and then we make the calls.</p></header>
<section class="full">{film("yacht","A yacht under way at sea",cls="",k="w").replace('<div class="">','').replace('</div>','')}</section>
<section style="padding:clamp(56px,8vw,110px) 0"><div class="rail" style="margin-top:0">{"".join(f'<a href="{ask(t)}">{pic(n,a,sizes="430px")}<h3>{b}</h3></a>' for n,a,b,t in THEMES)}</div></section>
<section class="sec tight"><h2>The year ahead.</h2><p class="lead soft">The weeks people ask us for most. Pick one, or ask for anything else.</p><ul class="cal" data-cal>{"".join(f'<li data-end="{e.get("ends_on") or e["starts_on"]}"><a href="{place(e["places"][0])}"><span>{int(e["starts_on"][8:])} {["","January","February","March","April","May","June","July","August","September","October","November","December"][int(e["starts_on"][5:7])]} {e["starts_on"][:4]}{"" if e.get("dates_fixed") else ", usual date"}</span><h3>{esc(e["title"])}</h3><span>{esc(", ".join(p.split(",")[0] for p in e["places"]))}</span></a></li>' for e in sorted(EV,key=lambda e:e["starts_on"]))}</ul></section>
<section class="sec dark"><h2>Something else in mind?</h2><p class="lead soft">A dinner, a journey, a proposal, a house for forty. If it can be arranged, we will find the person.</p><div class="row"><a class="btn" href="/contact?about=Experience">Tell us</a></div></section>
<script>document.querySelectorAll("[data-end]").forEach(function(l){{if(l.dataset.end<new Date().toISOString().slice(0,10))l.remove()}})</script>''',img="/images/lifestyle/table.jpg")

SV=[("Yachts","A day boat or a crewed week on the water.","maiora","A yacht at anchor with a slide into the sea"),("Private jets","Door to door, on your timetable.","jet","A private jet with its door open"),("Cars and chauffeurs","A car waiting on arrival, a driver for the nights.","car","A yellow sports car in a glass showroom"),("Dining and nights","The tables and the guest lists that are hard to get.","table","A set table in front of a lit bar"),("Private visits","Museums after closing, cellars, workshops.","palazzo","A salon with a chandelier and tall windows")]
MORE=[("Helicopters","Airport to house, or a lunch two islands away."),("Private chefs","One dinner or every meal of the stay."),("Staff","Housekeeping, a nanny, a butler, a trainer."),("Arrival","The fridge stocked, the house ready, flowers on the table."),("Wellness","A masseuse on the terrace, a yoga teacher at sunrise."),("Celebrations","Birthdays, anniversaries, a proposal, a wedding."),("Anything else","If it can be arranged, we will find the person.")]
page("services","Services | NQL Group","Getting there, the people in the house, the tables, the boat. One team arranges the whole stay, and acts only for you.",f'''
<header class="phead"><h1>We look after the whole stay.</h1><p class="lead soft">Finding the house is half of it. The other half is everything around it: getting there, the people in the house, the tables, the boat, the evening that goes right.</p></header>
<section class="sec tight"><div class="house mix">{"".join(f'<a class="home" href="{"/private-jets" if a=="Private jets" else "/contact?about=yachts" if a=="Yachts" else ask(a)}">{pic(n,al)}<h3>{a}</h3><p>{b}</p></a>' for a,b,n,al in SV)}</div>
<ul class="ways">{"".join(f'<li><a href="{ask(a)}"><b>{a}</b><span>{b}</span></a></li>' for a,b in MORE)}</ul></section>
<section class="sec dark"><h2>With every stay.</h2>{four([("Looked after, start to finish","We plan the stay with you, book what you ask for, and we are there for you while you are away."),("Straight answers before you book","Which house, which week, what it really costs. We answer the questions first, so the booking holds no surprises."),("Homes we have seen","Every house we offer comes from a partner we know. We tell you what it is really like, including what the photos do not show."),("The owner's price","You pay the price the owner sets. We are paid by our partners, not by a fee added to your bill.")])}<div class="row" style="margin-top:56px"><a class="btn" href="/contact">Tell us about the stay</a></div></section>''',img="/images/lifestyle/yacht.jpg")

page("about","About | NQL Group","NQL Group is a Nordic company that acts for people who want a life abroad. We find the home, rent the villa or the yacht, and arrange the days that make a place yours.",f'''
<header class="phead"><h1 style="max-width:11em">One team, on your side, wherever you want to be.</h1></header>
<section class="full half">{pic("coast","A coastal village at dusk",True,cls="",sizes="100vw").replace('<div class="">','').replace('</div>','')}</section>
<section class="sec pair w" style="align-items:start"><h2>A Nordic company for people who want a life abroad.</h2><div><p class="lead" style="margin-top:0">We find the home, we rent the villa or the yacht, and we arrange the days and evenings that make a place yours.</p><p class="lead soft">We are not an agency and we hold no listings. Everyone we bring in, from the local lawyer to the chef, is someone we have chosen and would use ourselves.</p><p class="lead soft">Buying, renting or travelling abroad should feel like being looked after by a friend who happens to know everyone. Customer service is not a department here. It is the whole company.</p></div></section>
<section class="sec dark"><h2>What we hold ourselves to.</h2>{four(PROM)}</section>
<section class="sec"><h2>Five ways we help.</h2><ul class="ways">{"".join(f'<li><a href="{u}"><b>{a}</b><span>{b}</span></a></li>' for a,b,u in WAYS)}</ul></section>''',img="/images/prop24-main.jpg")

CH=[("Purchase","Buying a home","A place to own"),("Invest","Investing","Projects and returns"),("Rent","Renting","A villa, a yacht, a season"),("Sell","Selling a property","You own, we find the buyer"),("Experience","An experience","Anything else, we arrange it")]
page("contact","Contact | NQL Group","Tell us what you have in mind. We reply the same day, in English, Norwegian, Swedish, Danish, Icelandic or Dutch.",f'''
<div class="sec pair w" style="align-items:start;padding-top:clamp(48px,7vw,96px)"><div class="stick"><h1 style="font-size:clamp(42px,6vw,84px)">What do you have in mind?</h1><p class="lead soft">We reply the same day, in your language.</p><div class="row"><a class="btn" href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a class="more" href="mailto:info@nqlgroup.com">info@nqlgroup.com</a></div><p style="margin-top:22px"><a class="more" href="/request-meeting">Would you rather meet?</a></p></div>
<form id="contact" class="f" method="POST" action="/api/lead">{hid("mkjwkbzq","New contact enquiry - NQL Group",project_interest="",purpose="",location_detail="")}<input type="hidden" name="enquiry_type" value="" disabled>
<div class="choose" style="margin-top:0">{"".join(f'<button type="button" data-choice="{k}" aria-pressed="false">{a}<small>{b}</small></button>' for k,a,b in CH)}</div>
<div data-fields hidden class="f" style="scroll-margin-top:100px;padding-top:16px"><div class="f g2">{WHO}<label class="all" data-budget><span>Budget</span><input name="budget"></label><label class="all"><span data-ask>How can we help you?</span> *<textarea name="message" required rows="4"></textarea></label></div>
<fieldset class="chips" data-extras><legend class="soft" style="margin-bottom:14px;padding:0">Shall we also arrange any of these?</legend>{CHIPS}</fieldset>{NL}{OK}<div class="row" style="margin:0"><button class="btn" type="submit">Send</button><a class="more" data-wa href="{WA}" target="_blank" rel="noopener">Or send it on WhatsApp</a></div></div></form></div>''',js=("/js/contact.js",),img="/images/prop12-main.jpg")

page("private-jets","Private jets | NQL Group","Private jets, available worldwide. Tell us where and when, and we arrange the aircraft, the crew and the car waiting at both ends.",f'''
<section class="sec pair" style="padding-top:clamp(40px,6vw,80px)"><div><h1>Private jets.</h1><p class="lead soft">Available worldwide. Tell us where and when, and we arrange the aircraft, the crew and the car waiting at both ends.</p><div class="row"><a class="btn" href="#ask">Ask for a flight</a></div></div>{pic("jetcoat","A man walking from a jet across the snow",True)}</section>
<section class="sec dark">{four([("Worldwide","Jets available on every continent, from light jets to long range."),("Any hour","Private terminals, your own schedule, no queue."),("One contact","We book the flight, the car and the house together.")],"x3").replace('class="four x3"','class="four x3" style="margin:0"')}</section>
<section class="sec pair" id="ask" style="align-items:start">{pic("jet","A private jet with its door open")}<div><h2>Where, and when.</h2><p class="lead soft">One message is enough. We come back to you with an aircraft and a price.</p><form class="sign f g2" method="POST" action="/api/lead" style="margin-top:28px">{hid("mkjwkbzq","New private jet enquiry - NQL Group",project_interest="Private jet",enquiry_type="Rental enquiry",page_url="https://www.nqlgroup.com/private-jets")}{WHO}<label class="all">From, to, date and how many of you *<textarea name="message" required rows="3"></textarea></label><div class="all">{OK}</div><div class="all"><button class="btn" type="submit">Send</button></div></form></div></section>''',img="/images/jets/jet-og.jpg")

CO=["Italy","Spain","Portugal","France","Greece","Cyprus","Malta","Croatia","Montenegro","Turkey","Morocco"]
KI=["Villa","Farmhouse or country house","Apartment or townhouse","Estate with land","Vineyard or winery","Hotel or business"]
page("sell","Sell your property | NQL Group","We come to the house, film the tour and put it in front of Nordic and American buyers who are already looking. Our fee is paid only on completion.",f'''
<section class="sec pair" style="padding-top:clamp(40px,6vw,80px)"><div><h1>We already know who is buying.</h1><p class="lead soft">We come to your house, film the tour, shoot a 360° walkthrough if you want one, and put it in front of Nordic and American buyers who are already looking.</p><div class="row"><a class="btn" href="#ask">Tell us about your property</a></div></div>{pic("h-7","A villa and pool near Vasanello at sunset",True)}</section>
<section class="sec tight"><h2>One day on site.</h2><p class="lead soft">A villa near Vasanello, north of Rome. The house and the garden on camera, and the film went to our buyers, into our advertising and to our partner agencies the same week.</p><iframe class="vid" src="https://www.youtube-nocookie.com/embed/Ug_VaXy7CeI" title="Film of the villa near Vasanello" loading="lazy" allowfullscreen></iframe></section>
<section class="sec dark"><h2>How it goes.</h2>{four([("First, you tell us about the house.","Two minutes in the form below, or we call you."),("Then we come and film it.","The tour on camera, a 360° walkthrough if you want one, and the house looking its best."),("We market it.","To our buyers, our advertising in the Nordics and the US, and our partner agencies. Off market if you prefer."),("You sell.","We bring only buyers who have seen the film and still want to come. Completion runs through your agent or a notary as usual.")])}</section>
<section class="sec pair" id="ask" style="align-items:start"><div><h2>What it costs.</h2><p class="lead">Nothing to register a property with us.</p><p class="lead soft">The visit, the film and the marketing are agreed with you in writing before we book the trip, and our fee on the sale is paid only on completion.</p><p class="lead soft">Nothing about your property is shown to anyone without your say so.</p></div>
<div><h2>Tell us about it.</h2><p class="lead soft">We come back within a working day and tell you honestly whether we have a buyer who fits.</p><form class="sign f g2" method="POST" action="/api/lead" style="margin-top:28px">{hid("mkjwkbzq","Seller enquiry - NQL Group",enquiry_type="Seller enquiry")}{fld("first_name","Your name",req=True,ac="name")}{fld("phone","Phone","tel",True,"tel")}{fld("email","Email","email",True,"email")}<label>Country *<select name="country" required><option value="">Choose a country</option>{"".join(f"<option>{c}</option>" for c in CO)}</select></label>{fld("location_detail","Town or area")}<label>Sort of property<select name="kinds"><option value="">Choose one</option>{"".join(f"<option>{c}</option>" for c in KI)}</select></label>{fld("budget","Asking price, roughly")}<label class="all">About the house<textarea name="message" rows="3" placeholder="Bedrooms, land, condition, whether it is with an agency"></textarea></label><p class="all soft" style="font-size:16px">Your details are used to reply to you and to match your property with our buyers, nothing else. <a href="/privacy">Privacy policy</a></p><div class="all"><button class="btn" type="submit">Send</button></div></form></div></section>''',img="/images/prop7-main.jpg")

TW=["Aspen, Colorado","Vail, Colorado","Beaver Creek, Colorado","Telluride, Colorado","Park City, Utah","Jackson Hole, Wyoming","Sun Valley, Idaho","Lake Tahoe, Nevada"]
page("winter","Winter in the mountains | NQL Group","Private homes in Aspen, Vail, Park City, Jackson Hole and the towns around them. The house, the chef, the cars and the guides, all arranged for you.",f'''
<section class="full"><img src="/media/film/ski-w.webp" alt="" fetchpriority="high"><video data-film="/media/film/ski-w.mp4" muted playsinline poster="/media/film/ski-w.webp" aria-hidden="true" tabindex="-1" style="position:absolute;inset:0"></video></section>
<header class="phead"><h1>The American mountains, this winter.</h1><p class="lead soft">Private homes and estates in Aspen, Vail, Park City, Jackson Hole and the towns around them. The house, the chef, the staff, the cars from the airport, the ski guides, the long table in the evening: we arrange all of it. Our help costs you nothing.</p><div class="row"><a class="btn" href="#ask">Ask for a house</a></div></header>
<section class="sec tight pair"><div><h2>January and February.</h2><p class="lead soft">The quiet weeks after New Year. The same houses, better prices, and the mountain to yourselves.</p></div>{pic("aperol","A glass raised in front of snowy peaks")}</section>
<section class="sec dark"><h2>Eight towns.</h2><ul class="names">{"".join(f'<li><a href="{place(t)}">{t.split(", ")[0]}<small>{t.split(", ")[1]}</small></a></li>' for t in TW)}</ul></section>
<section class="sec pair">{pic("glacier","A long table in the snow under the peaks")}<div><h2>Bring the team.</h2><p class="lead soft">An offsite, a leadership week, a celebration of a good year. One house for the whole team instead of a hotel, with the meeting room, the chef, the ski guides and the evenings arranged. One call, one invoice, and we take care of the rest.</p><div class="row"><a class="btn line" href="{ask("Company trip")}">Plan a company trip</a></div></div></section>
<section class="sec tight" id="ask"><h2>Dates, town, and how many of you.</h2><p class="lead soft">We come back the same day with houses and prices.</p><form class="sign f" method="POST" action="/api/lead" style="margin-top:36px">{hid("mkjwkbzq","New winter rental enquiry - NQL Group",enquiry_type="Rental enquiry",purpose="Rent",project_interest="Winter in the mountains",page_url="https://www.nqlgroup.com/winter")}
<div class="f g2">{WHO}<label>Town<select name="location_detail"><option value="">Any of the eight towns</option>{"".join(f"<option>{t}</option>" for t in TW)}</select></label>{fld("budget","Budget, per night or for the stay",req=True)}{fld("arrival","Arrival","date",True)}{fld("departure","Departure","date",True)}{fld("adults","Adults","number",True,"",'min="1" max="99" inputmode="numeric"')}{fld("children","Children","number",False,"",'min="0" max="99" inputmode="numeric"')}</div>
<fieldset class="chips"><legend class="soft" style="margin-bottom:14px;padding:0">It must have</legend>{"".join(f'<label><input type="checkbox" name="must_haves" value="{m}"><span>{m}</span></label>' for m in ["Hot tub","Cinema","Gym","Views"])}</fieldset>
<details><summary class="more" style="cursor:pointer">More about the stay, if you like</summary><div class="f g2" style="margin-top:20px">{fld("children_ages","Children's ages")}{fld("pets","Any pets")}<label>In town or on the slope<select name="home_setting"><option value="">No preference</option><option>In town</option><option>Ski-in ski-out</option></select></label>{fld("home_style","The style you prefer")}{fld("jet_from","Where the jet should depart from")}{fld("jet_people","How many will fly","number",False,"",'min="1" max="99"')}<p class="all soft">Owners ask for this before confirming a stay over the holidays.</p>{fld("age","Age","number",False,"",'min="18" max="110"')}{fld("based_in","Country of residence",ac="country-name")}{fld("occupation","Occupation")}<label>Are we the only ones you are working with?<select name="working_with"><option value="">Choose</option><option>Only NQL Group</option><option>NQL Group and others</option></select></label></div></details>
<label>Anything else<textarea name="message" rows="2"></textarea></label>{OK}<div class="row" style="margin:0"><button class="btn" type="submit">Send</button><a class="more" href="{WA}?text={quote("Hello NQL, I am looking at a house in the mountains this winter.")}" target="_blank" rel="noopener">Or on WhatsApp</a></div></form></section>''',img="/images/lp/ski-og.jpg")

# ---------------------------------------------------------------- older pages
def cut(s,start,tag):
    """Remove the element that opens at start, counting nested tags."""
    n=0
    for m in re.finditer(rf"<(/?){tag}\b",s[start:]):
        n+= -1 if m[1] else 1
        if n==0:
            e=s.index(">",start+m.start())+1; return s[:start]+s[e:]
    return s
BUILT={"index","destinations","properties","experiences","services","about","contact","private-jets","sell","winter"}|{"property-"+h["slug"] for h in HOMES}
def older():
    for f in sorted(glob.glob("*.html")):
        n=f[:-5]
        if n in BUILT: continue
        s=open(f).read()
        if "<nav" not in s or "q-head" in s: continue
        m=re.search(r'<header class="glass-nav',s); 
        i=m.start() if m else s.index("<nav"); s=cut(s,i,"header" if m else "nav"); s=s[:i]+header("/"+n)+s[i:]
        k=re.search(r'<div\s+id="mobile-menu"',s)
        if k: s=cut(s,k.start(),"div")
        i=s.index("<footer"); s=cut(s,i,"footer"); s=s[:i]+footer()+s[i:]
        k=re.search(r'<a\s+href="https://wa\.me/3548572319"[^>]*class="fixed',s)
        if k: s=cut(s,k.start(),"a")
        k=re.search(r'<div[^>]*class="[^"]*fixed[^"]*"[^>]*>\s*<button type="button" data-langs',s)
        if k: s=cut(s,k.start(),"div")
        s=s.replace("</head>",f'<link rel="stylesheet" href="/css/shell.css{V}"><script src="/js/site.js{V}" defer></script></head>',1)
        open(f,"w").write(s)
older()
