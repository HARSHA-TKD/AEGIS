import { useEffect, useState } from "react";
import { ExternalLink, Newspaper, RefreshCw } from "lucide-react";
import { api, errorMessage, type ApiIntelNewsItem } from "../lib/api";
import { useToast } from "./ui/Toaster";
import { Button } from "./ui/Button";

function timeAgo(value: string) {
  const delta = Date.now() - new Date(value).getTime();
  const hours = Math.max(1, Math.floor(delta / 3600000));
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}

export function CyberNewsFeed() {
  const toast = useToast();
  const [items, setItems] = useState<ApiIntelNewsItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);

  const load = async (signal?: AbortSignal) => {
    setLoading(true);
    try {
      const rows = await api.intelNews({ limit: 8, signal });
      setItems(rows);
    } catch (error) {
      if ((error as Error).name !== "AbortError") {
        toast({ title: "Cyber news unavailable", message: errorMessage(error), tone: "danger" });
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const controller = new AbortController();
    void load(controller.signal);
    return () => controller.abort();
  }, []);

  const sync = async () => {
    setSyncing(true);
    try {
      await api.syncIntelNews();
      await load();
    } catch (error) {
      toast({ title: "News sync failed", message: errorMessage(error), tone: "danger" });
    } finally {
      setSyncing(false);
    }
  };

  return (
    <section className="card cyber-news-card">
      <div className="card-head compact">
        <div>
          <div className="card-eyebrow"><Newspaper size={14} /> Daily cyber news</div>
          <h2>Real-world security headlines</h2>
          <p className="card-sub">Live cybersecurity news from trusted public feeds, refreshed daily.</p>
        </div>
        <Button size="sm" variant="ghost" icon={<RefreshCw size={14} />} loading={syncing} onClick={() => void sync()}>
          Refresh news
        </Button>
      </div>
      <div className="cyber-news-grid">
        {loading ? (
          <div className="cyber-news-empty">Loading news...</div>
        ) : items.length === 0 ? (
          <div className="cyber-news-empty">No news loaded yet. Use Refresh news.</div>
        ) : (
          items.map((item) => (
            <a className="cyber-news-item" key={item.id} href={item.url} target="_blank" rel="noreferrer">
              <div className="cyber-news-meta">
                <span className="pill pill-neutral">{item.source}</span>
                <span>{timeAgo(item.publishedAt)}</span>
              </div>
              <strong>{item.title}</strong>
              <p>{item.summary || "Open source for full details."}</p>
              <span className="cyber-news-link">Read source <ExternalLink size={13} /></span>
            </a>
          ))
        )}
      </div>
    </section>
  );
}
