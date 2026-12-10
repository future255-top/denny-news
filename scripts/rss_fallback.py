import json, datetime, urllib.request, urllib.parse, xml.etree.ElementTree as ET, pathlib, email.utils
from zoneinfo import ZoneInfo
tz=ZoneInfo("Europe/Bratislava")
today=datetime.datetime.now(tz).date()
yesterday=today-datetime.timedelta(days=1)
p=pathlib.Path("editions.json")
data=json.loads(p.read_text())
if any(e["date"] == str(today) for e in data["editions"]):
    print(f"Edition {today} already exists; no change")
    raise SystemExit(0)
queries={"AI":"artificial intelligence models agents","Technológie":"technology chips software","Trhy":"stock markets gold oil bitcoin","Biznis":"business companies earnings","Politika":"world politics international"}
stories=[]; seen=set()
for category,query in queries.items():
    q=f"{query} after:{yesterday} before:{today}"
    url="https://news.google.com/rss/search?"+urllib.parse.urlencode({"q":q,"hl":"en-US","gl":"US","ceid":"US:en"})
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"DENNY News RSS reader"})
        with urllib.request.urlopen(req,timeout=25) as r: root=ET.fromstring(r.read())
        count=0
        for item in root.findall("./channel/item"):
            date=email.utils.parsedate_to_datetime(item.findtext("pubDate")).astimezone(tz).date()
            title=item.findtext("title","").strip(); link=item.findtext("link","")
            if date!=yesterday or not title or not link or title.casefold() in seen: continue
            seen.add(title.casefold())
            source=item.findtext("source","Zdroj RSS")
            stories.append({"category":category,"title":title,"body":"Titulok zo zdroja "+source+". Obsah článku nebol nezávisle overený ani preložený.","impact":"Záložný prehľad odkazov, nie overená redakčná analýza.","sources":[{"label":source,"url":link}]})
            count+=1
            if count>=4: break
    except Exception as exc: print(category,repr(exc))
if not stories: raise SystemExit("No dated RSS results; no publication")
data["editions"].append({"date":str(today),"title":"Záložný RSS prehľad","summary":f"Spravodajské obdobie {yesterday}. Automatický výber titulkov; nejde o overené DENNY noviny. Bez potvrdených trhových údajov a analýz.","stories":stories})
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
