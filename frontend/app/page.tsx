"use client";

import { useEffect, useMemo, useState } from "react";

type Article = {
  id: string;
  title: string;
  summary: string;
  source: string;
  region: string;
  country: string;
  language: string;
  publishedAt: string;
  category: string;
  image: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const regions = ["Asia", "Europe", "North America", "South America", "Africa"];
const STATIC_ARTICLES: Article[] = [
  { id:"jp-ai-policy", title:"Japan proposes new framework for responsible AI deployment", summary:"Japan's government has outlined a framework intended to encourage AI innovation while strengthening safety and transparency.", source:"Nikkei Asia", region:"Asia", country:"Japan", language:"English", publishedAt:"2026-12-18T08:20:00Z", category:"Technology", image:"https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=1200&q=80" },
  { id:"eu-energy-grid", title:"EU states agree to accelerate cross-border power grid upgrades", summary:"European ministers backed a plan to expand shared infrastructure.", source:"Euractiv", region:"Europe", country:"European Union", language:"English", publishedAt:"2026-12-18T06:45:00Z", category:"Energy", image:"https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?auto=format&fit=crop&w=1200&q=80" },
  { id:"kr-semiconductor", title:"韓国の半導体企業、次世代製造拠点への投資を拡大", summary:"韓国の主要な半導体企業が設備投資を拡大すると発表しました。", source:"Yonhap", region:"Asia", country:"South Korea", language:"Japanese", publishedAt:"2026-12-17T22:10:00Z", category:"Business", image:"https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1200&q=80" },
];

export default function Home() {
  const [query, setQuery] = useState("");
  const [selectedRegions, setSelectedRegions] = useState<string[]>([]);
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [sourceCount, setSourceCount] = useState(0);

  async function runSearch() {
    setLoading(true);
    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (selectedRegions.length) params.set("regions", selectedRegions.join(","));
    try {
      const response = await fetch(`${API_URL}/search?${params}`);
      const data = await response.json();
      setArticles(data.results || []);
      fetch(`${API_URL}/sources`)
        .then((response) => response.json())
        .then((sourceData) => setSourceCount(sourceData.count || 0))
        .catch(() => undefined);
    } catch {
      setArticles(STATIC_ARTICLES);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    runSearch();
    fetch(`${API_URL}/sources`)
      .then((response) => response.json())
      .then((data) => setSourceCount(data.count || 0))
      .catch(() => setSourceCount(0));
  }, []);

  const regionLabel = useMemo(
    () => (selectedRegions.length ? selectedRegions.join("、") : "全球"),
    [selectedRegions],
  );

  function toggleRegion(region: string) {
    setSelectedRegions((current) =>
      current.includes(region) ? current.filter((item) => item !== region) : [...current, region],
    );
  }

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="/261219/">WORLDLINE</a>
        <nav>
          <a className="active" href="/261219/">探索</a>
          <a href="#saved">收藏</a>
        </nav>
        <button className="language">繁體中文⌄</button>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">GLOBAL INTELLIGENCE</p>
          <h1>看見世界正在發生的事。</h1>
          <p className="subtitle">跨語言蒐集、依地區篩選，並以一種語言閱讀全球新聞。</p>
        </div>
        <form
          className="search"
          onSubmit={(event) => {
            event.preventDefault();
            runSearch();
          }}
        >
          <span>⌕</span>
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="搜尋主題、公司或事件..."
          />
          <button type="submit">搜尋</button>
        </form>
      </section>

      <section className="filters">
        <div>
          <span className="filter-label">地區</span>
          <div className="chips">
            {regions.map((region) => (
              <button
                key={region}
                className={selectedRegions.includes(region) ? "chip selected" : "chip"}
                onClick={() => toggleRegion(region)}
              >
                {region}
              </button>
            ))}
          </div>
        </div>
        <button className="apply" onClick={runSearch}>套用篩選</button>
      </section>

      <section className="feed">
        <div className="feed-heading">
          <div>
            <p className="eyebrow">LATEST STORIES</p>
            <h2>{query ? `「${query}」的搜尋結果` : "今日全球焦點"}</h2>
          </div>
          <p>{regionLabel} · {articles.length} 則報導 · 已記錄 {sourceCount} 個來源網域</p>
        </div>

        {loading ? (
          <div className="empty">載入報導中...</div>
        ) : articles.length === 0 ? (
          <div className="empty">沒有符合條件的報導。請調整關鍵字或地區。</div>
        ) : (
          <div className="grid">
            {articles.map((article, index) => (
              <a className={index === 0 ? "card featured" : "card"} href={`/261219/article/${article.id}`} key={article.id}>
                <div className="image" style={{ backgroundImage: `url("${article.image}")` }}>
                  <span>{article.category}</span>
                </div>
                <div className="card-body">
                  <div className="meta">
                    <b>{article.source}</b>
                    <span>{article.country} · {article.language}</span>
                  </div>
                  <h3>{article.title}</h3>
                  <p>{article.summary}</p>
                  <div className="card-footer">
                    <span>{new Date(article.publishedAt).toLocaleDateString("zh-TW")}</span>
                    <span>閱讀報導 →</span>
                  </div>
                </div>
              </a>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
