import json, os, time, urllib.request, datetime
# Same sector order as index.html. Edit the tickers if you like.
SECTORS = ["AAPL MSFT NVDA ORCL ADBE", "JNJ PFE MRK ABBV UNH", "JPM BAC GS MS AXP",
           "AMZN COST WMT TJX MCD", "HON CAT GE UNP LMT", "XOM CVX COP SLB EOG"]
UA = {"User-Agent": "FilingBrain " + os.environ["SEC_EMAIL"]}

def get(url):
    time.sleep(0.2)  # stay well within SEC's rate limit
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)

cik = {v["ticker"]: v["cik_str"] for v in get("https://www.sec.gov/files/company_tickers.json").values()}
out = []
for s, names in enumerate(SECTORS):
    for t in names.split():
        if t not in cik:
            continue
        r = get(f"https://data.sec.gov/submissions/CIK{cik[t]:010d}.json")["filings"]["recent"]
        found = 0
        for form, date, acc, doc in zip(r["form"], r["filingDate"], r["accessionNumber"], r["primaryDocument"]):
            if form in ("8-K", "10-Q", "10-K"):
                url = f"https://www.sec.gov/Archives/edgar/data/{cik[t]}/{acc.replace('-', '')}/{doc}"
                out.append({"s": s, "t": t, "f": form, "d": date, "u": url})
                found += 1
                if found == 3:
                    break
out.sort(key=lambda f: f["d"], reverse=True)
os.makedirs("site", exist_ok=True)
json.dump({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "filings": out}, open("site/filings.json", "w"))
