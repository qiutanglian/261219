import os
import json
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


app = FastAPI(title="Global News Prototype API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


ARTICLES = [
    {
        "id": "jp-ai-policy",
        "title": "Japan proposes new framework for responsible AI deployment",
        "summary": "Japan's government has outlined a framework intended to encourage AI innovation while strengthening safety and transparency requirements.",
        "content": "Japan's government has outlined a proposed framework intended to encourage AI innovation while strengthening safety, accountability and transparency requirements. The proposal would create clearer guidance for businesses developing and deploying advanced AI systems, and asks industry to consult with regulators, researchers and civil society.\n\nOfficials said the framework will prioritize practical, risk-based safeguards rather than broad restrictions. Companies may be asked to document key decisions, disclose system limitations and establish mechanisms for handling incidents. Public consultation is expected before the policy is finalized.",
        "source": "Nikkei Asia",
        "region": "Asia",
        "country": "Japan",
        "language": "English",
        "publishedAt": "2026-12-18T08:20:00Z",
        "category": "Technology",
        "url": "https://asia.nikkei.com/",
        "image": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "id": "eu-energy-grid",
        "title": "EU states agree to accelerate cross-border power grid upgrades",
        "summary": "European ministers backed a plan to expand shared infrastructure and reduce bottlenecks in the region's electricity network.",
        "content": "European Union ministers have backed an accelerated program to expand cross-border power grid infrastructure. The plan aims to reduce congestion, improve reliability and support additional renewable energy capacity.\n\nThe agreement focuses on permitting reform and coordinated investment across member states. Officials said projects considered to be strategically important could receive faster approvals, while local communities would still have opportunities to provide input.",
        "source": "Euractiv",
        "region": "Europe",
        "country": "European Union",
        "language": "English",
        "publishedAt": "2026-12-18T06:45:00Z",
        "category": "Energy",
        "url": "https://www.euractiv.com/",
        "image": "https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "id": "kr-semiconductor",
        "title": "韓国の半導体企業、次世代製造拠点への投資を拡大",
        "summary": "韓国の主要な半導体企業が、設備投資を拡大し高度な製造能力を強化すると発表しました。",
        "content": "韓国の主要な半導体企業は、次世代チップ製造拠点への投資を拡大すると発表しました。計算処理能力の需要が高まる一方で、サプライチェーンの安定化が企業戦略の重要な課題となっています。\n\n新たな投資は、研究開発、人材育成、設備更新を含む長期計画の一部です。政府関係者は、この計画が地域経済と技術競争力を支える可能性があると述べました。",
        "source": "Yonhap",
        "region": "Asia",
        "country": "South Korea",
        "language": "Japanese",
        "publishedAt": "2026-12-17T22:10:00Z",
        "category": "Business",
        "url": "https://en.yna.co.kr/",
        "image": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "id": "br-amazon-monitoring",
        "title": "Brasil amplia programa de monitoramento da Amazônia",
        "summary": "O governo anunciou novas ferramentas para identificar mudanças ambientais e apoiar equipes de fiscalização.",
        "content": "O governo brasileiro anunciou uma expansão do programa de monitoramento da Amazônia. O novo sistema combinará imagens por satélite, dados climáticos e alertas locais para identificar mudanças ambientais.\n\nAs autoridades afirmam que os dados serão usados para apoiar equipes de fiscalização e permitir respostas mais rápidas. Organizações ambientais pediram transparência na divulgação das informações e maior participação das comunidades locais.",
        "source": "Agência Brasil",
        "region": "South America",
        "country": "Brazil",
        "language": "Portuguese",
        "publishedAt": "2026-12-17T19:30:00Z",
        "category": "Environment",
        "url": "https://agenciabrasil.ebc.com.br/",
        "image": "https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "id": "ke-climate-finance",
        "title": "Kenya launches clean transport fund for regional cities",
        "summary": "The fund will support electric buses, charging infrastructure and commuter rail planning in several fast-growing cities.",
        "content": "Kenya has launched a clean transport fund intended to support electric buses, charging infrastructure and commuter rail planning in several fast-growing cities. The initiative brings together public financing and private investment.\n\nOfficials expect the program to reduce urban transport emissions and improve access to reliable mobility. The first projects are expected to begin in Nairobi and extend to other regional hubs after initial feasibility studies.",
        "source": "The EastAfrican",
        "region": "Africa",
        "country": "Kenya",
        "language": "English",
        "publishedAt": "2026-12-17T14:05:00Z",
        "category": "Climate",
        "url": "https://www.theeastafrican.co.ke/",
        "image": "https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "id": "us-space-weather",
        "title": "U.S. agencies coordinate a stronger space-weather warning system",
        "summary": "Researchers and agencies are developing faster alerts for solar activity that can disrupt satellites and power grids.",
        "content": "United States agencies are coordinating work on a faster space-weather warning system to protect satellites, aviation systems and electrical infrastructure. The effort would combine observations from multiple spacecraft and ground-based instruments.\n\nScientists say improved forecasts could give operators more time to prepare for geomagnetic disturbances. The project includes plans for public alerts and targeted briefings for critical infrastructure owners.",
        "source": "NOAA",
        "region": "North America",
        "country": "United States",
        "language": "English",
        "publishedAt": "2026-12-16T21:00:00Z",
        "category": "Science",
        "url": "https://www.noaa.gov/",
        "image": "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?auto=format&fit=crop&w=1200&q=80",
    },
]

DATA_DIR = Path(__file__).parent / "data"
SOURCE_FILE = DATA_DIR / "discovered_sources.json"
DATA_DIR.mkdir(exist_ok=True)
if not SOURCE_FILE.exists():
    SOURCE_FILE.write_text("[]", encoding="utf-8")

ARTICLE_CACHE = {}
LAST_GDELT_REQUEST = 0.0

COUNTRY_REGION = {
    "United States": "North America", "Canada": "North America", "Mexico": "North America",
    "Brazil": "South America", "Argentina": "South America", "Chile": "South America",
    "United Kingdom": "Europe", "France": "Europe", "Germany": "Europe", "Italy": "Europe",
    "Japan": "Asia", "South Korea": "Asia", "China": "Asia", "India": "Asia",
    "Kenya": "Africa", "South Africa": "Africa", "Nigeria": "Africa", "Egypt": "Africa",
}


def register_source(url: str) -> None:
    domain = urlparse(url).netloc.lower()
    if not domain:
        return
    sources = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    if domain not in sources:
        sources.append(domain)
        SOURCE_FILE.write_text(json.dumps(sorted(sources), ensure_ascii=False, indent=2), encoding="utf-8")


def gdelt_search(query: str, regions: list[str]) -> list[dict]:
    global LAST_GDELT_REQUEST
    elapsed = time.monotonic() - LAST_GDELT_REQUEST
    if elapsed < 5:
        time.sleep(5 - elapsed)
    LAST_GDELT_REQUEST = time.monotonic()
    params = {
        "query": query or "news",
        "mode": "artlist",
        "format": "json",
        "maxrecords": "50",
        "sort": "HybridRel",
    }
    with httpx.Client(timeout=25) as client:
        response = client.get("https://api.gdeltproject.org/api/v2/doc/doc", params=params)
        response.raise_for_status()
        payload = response.json()

    results = []
    for index, item in enumerate(payload.get("articles", [])):
        url = item.get("url", "")
        if not url:
            continue
        register_source(url)
        country = item.get("sourcecountry") or "Unknown"
        region = COUNTRY_REGION.get(country, "Other")
        if regions and region not in regions:
            continue
        domain = urlparse(url).netloc.lower()
        seen = item.get("seendate", "")
        published = f"{seen[:4]}-{seen[4:6]}-{seen[6:8]}T{seen[9:11]}:{seen[11:13]}:00Z" if len(seen) >= 13 else "2026-12-19T00:00:00Z"
        article = {
            "id": f"gdelt-{index}-{abs(hash(url))}",
            "title": item.get("title") or domain,
            "summary": item.get("title") or "GDELT 搜尋結果",
            "content": item.get("title") or "",
            "source": domain,
            "region": region,
            "country": country,
            "language": item.get("language") or "Unknown",
            "publishedAt": published,
            "category": "News",
            "url": url,
            "image": item.get("socialimage") or "https://images.unsplash.com/photo-1504711434969-e33886168f5c?auto=format&fit=crop&w=1200&q=80",
        }
        ARTICLE_CACHE[article["id"]] = article
        results.append(article)
    return results


class TranslateRequest(BaseModel):
    text: str
    target: str = "zh-TW"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/search")
def search(q: str = Query(default=""), regions: str = Query(default="")):
    selected = [item for item in regions.split(",") if item]
    if q:
        try:
            live_results = gdelt_search(q, selected)
            if live_results:
                return {"query": q, "count": len(live_results), "results": live_results, "provider": "gdelt"}
        except Exception as exc:
            print(f"GDELT search failed: {exc}")
    query = q.strip().lower()
    results = []
    for article in ARTICLES:
        if selected and article["region"] not in selected:
            continue
        haystack = " ".join(
            [article["title"], article["summary"], article["category"], article["country"]]
        ).lower()
        if query and query not in haystack:
            continue
        results.append(article)
    return {"query": q, "count": len(results), "results": results, "provider": "mock-fallback"}


@app.get("/articles/{article_id}")
def article(article_id: str):
    if article_id in ARTICLE_CACHE:
        item = dict(ARTICLE_CACHE[article_id])
        if item["url"] and item["content"] == item["title"]:
            try:
                with httpx.Client(timeout=12, follow_redirects=True) as client:
                    response = client.get(item["url"], headers={"User-Agent": "WorldlineNewsPrototype/1.0"})
                    response.raise_for_status()
                    soup = BeautifulSoup(response.text, "html.parser")
                    description = soup.select_one('meta[name="description"]')
                    og_description = soup.select_one('meta[property="og:description"]')
                    paragraphs = [p.get_text(" ", strip=True) for p in soup.select("article p") if len(p.get_text(" ", strip=True)) > 80]
                    extracted = "\n\n".join(paragraphs[:8])
                    if not extracted:
                        extracted = (og_description or description)["content"] if (og_description or description) else item["summary"]
                    item["content"] = extracted
            except Exception:
                pass
        return item
    for item in ARTICLES:
        if item["id"] == article_id:
            return item
    raise HTTPException(status_code=404, detail="Article not found")


@app.get("/sources")
def sources():
    discovered = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    return {"count": len(discovered), "domains": discovered}


@app.post("/translate")
async def translate(request: TranslateRequest):
    api_key = os.getenv("GOOGLE_TRANSLATION_API_KEY")
    if api_key:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                "https://translation.googleapis.com/language/translate/v2",
                params={"key": api_key},
                json={"q": request.text, "target": request.target, "format": "text"},
            )
            if response.status_code >= 400:
                raise HTTPException(status_code=502, detail="Translation provider failed")
            translated = response.json()["data"]["translations"][0]["translatedText"]
            return {"translatedText": translated, "provider": "google", "mock": False}

    return {
        "translatedText": "[原型翻譯] " + request.text,
        "provider": "mock",
        "mock": True,
    }
