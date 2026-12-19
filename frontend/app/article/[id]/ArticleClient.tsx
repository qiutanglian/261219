"use client";

import { useEffect, useState } from "react";

type Article = {
  id: string;
  title: string;
  summary: string;
  content: string;
  source: string;
  region: string;
  country: string;
  language: string;
  publishedAt: string;
  category: string;
  url: string;
  image: string;
};

const MOCK: Record<string, Article> = {
  "jp-ai-policy": {
    id: "jp-ai-policy", title: "Japan proposes new framework for responsible AI deployment",
    summary: "Japan's government has outlined a framework for safer AI innovation.",
    content: "Japan's government has outlined a proposed framework intended to encourage AI innovation while strengthening safety, accountability and transparency requirements.\n\nOfficials said the framework will prioritize practical, risk-based safeguards rather than broad restrictions.",
    source: "Nikkei Asia", region: "Asia", country: "Japan", language: "English",
    publishedAt: "2026-12-18T08:20:00Z", category: "Technology", url: "https://asia.nikkei.com/",
    image: "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?auto=format&fit=crop&w=1200&q=80",
  },
  "eu-energy-grid": {
    id: "eu-energy-grid", title: "EU states agree to accelerate cross-border power grid upgrades",
    summary: "European ministers backed shared electricity infrastructure upgrades.",
    content: "European Union ministers have backed an accelerated program to expand cross-border power grid infrastructure.\n\nThe agreement focuses on permitting reform and coordinated investment across member states.",
    source: "Euractiv", region: "Europe", country: "European Union", language: "English",
    publishedAt: "2026-12-18T06:45:00Z", category: "Energy", url: "https://www.euractiv.com/",
    image: "https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?auto=format&fit=crop&w=1200&q=80",
  },
};

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function ArticleClient({ id }: { id: string }) {
  const [article, setArticle] = useState<Article | null>(MOCK[id] || {
    id, title: "Global news prototype article", summary: "This static Pages preview includes the selected story.", content: "The complete FastAPI-backed edition provides live GDELT results and source discovery. This static preview is a demonstration of the reader experience.",
    source: "Prototype", region: "Global", country: "International", language: "English",
    publishedAt: "2026-12-19T00:00:00Z", category: "News", url: "https://gdeltproject.org/",
    image: "https://images.unsplash.com/photo-1504711434969-e33886168f5c?auto=format&fit=crop&w=1200&q=80",
  });
  const [translatedTitle, setTranslatedTitle] = useState("");
  const [translatedContent, setTranslatedContent] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/articles/${id}`)
      .then((response) => response.ok ? response.json() : Promise.reject())
      .then((data: Article) => setArticle(data))
      .catch(() => undefined);
  }, [id]);

  useEffect(() => {
    if (!article) return;
    fetch(`${API_URL}/translate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: `${article.title}\n\n${article.content}`, target: "zh-TW" }),
    })
      .then((response) => response.json())
      .then((translation) => {
        const sections = String(translation.translatedText || "").split("\n\n");
        setTranslatedTitle(sections.shift() || "");
        setTranslatedContent(sections.join("\n\n"));
      })
      .catch(() => undefined);
  }, [article]);

  if (!article) return <main className="reader-loading">找不到此報導</main>;

  return (
    <main className="reader">
      <header className="topbar">
        <a className="brand" href="/261219/">WORLDLINE</a>
        <nav><a href="/261219/">探索</a><a href="#saved">收藏</a></nav>
        <button className="language">繁體中文⌄</button>
      </header>
      <article>
        <a className="back" href="/261219/">← 返回探索</a>
        <div className="reader-kicker"><span>{article.category}</span>{article.country} · {article.region} · 原文：{article.language}</div>
        <h1>{translatedTitle || article.title}</h1>
        <div className="reader-byline"><b>{article.source}</b><span>{new Date(article.publishedAt).toLocaleString("zh-TW")}</span></div>
        <div className="reader-image" style={{ backgroundImage: `url("${article.image}")` }} />
        <div className="reader-content">
          {(translatedContent || article.content).split("\n\n").map((paragraph, index) => <p key={index}>{paragraph}</p>)}
        </div>
        <details className="original">
          <summary>查看原文</summary>
          <h2>{article.title}</h2>
          {article.content.split("\n\n").map((paragraph, index) => <p key={index}>{paragraph}</p>)}
        </details>
        <a className="source-link" href={article.url} target="_blank" rel="noreferrer">前往原始新聞網站 ↗</a>
      </article>
    </main>
  );
}
