import ArticleClient from "./ArticleClient";
import "./reader.css";

export function generateStaticParams() {
  return [
    "jp-ai-policy",
    "eu-energy-grid",
    "kr-semiconductor",
    "br-amazon-monitoring",
    "ke-climate-finance",
    "us-space-weather",
  ].map((id) => ({ id }));
}

export default async function ArticlePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <ArticleClient id={id} />;
}
