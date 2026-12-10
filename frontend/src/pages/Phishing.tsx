import { useMemo, useState } from "react";
import { AlertTriangle, CheckCircle2, Globe, Link2, Mail, MailWarning, ShieldAlert, ShieldCheck } from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { Button } from "../components/ui/Button";
import { useToast } from "../components/ui/Toaster";
import { api, errorMessage, type ApiPhishingResult } from "../lib/api";

const EMAIL_RE = /[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/gi;
const URL_RE = /(?:https?|hxxp|hxxps|ftp|www\.)[^\s<>"')\]}]+/gi;

function normalizeUrl(value: string): string {
  const cleaned = value
    .trim()
    .replace(/\[\.\]/g, ".")
    .replace(/\(\.\)/g, ".")
    .replace(/\[:\]/g, ":")
    .replace(/^hxxps:\/\//i, "https://")
    .replace(/^hxxp:\/\//i, "http://")
    .replace(/[.,;:!?)]*$/g, "");
  return cleaned.toLowerCase().startsWith("www.") ? `https://${cleaned}` : cleaned;
}

function dedupe(values: string[]): string[] {
  const seen = new Set<string>();
  const result: string[] = [];
  for (const value of values) {
    const key = value.trim().toLowerCase();
    if (key && !seen.has(key)) {
      seen.add(key);
      result.push(value.trim());
    }
  }
  return result;
}

export function Phishing() {
  const toast = useToast();
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ApiPhishingResult | null>(null);

  const preview = useMemo(() => {
    const emails = dedupe(text.match(EMAIL_RE) ?? []);
    const urls = dedupe([...(text.match(URL_RE) ?? []), url].filter(Boolean).map(normalizeUrl));
    return { emails, urls };
  }, [text, url]);

  const analyze = async () => {
    if (!text.trim() && !url.trim()) {
      toast({ title: "Add content", message: "Paste email text or URL to analyze", tone: "danger" });
      return;
    }
    setLoading(true);
    try {
      const res = await api.phishingAnalyze({ text, url: url || undefined });
      setResult(res);
      toast({ title: res.verdict, message: `Risk score: ${res.score}/100`, tone: res.score >= 45 ? "danger" : "success" });
    } catch (e) {
      toast({ title: "Analysis failed", message: errorMessage(e), tone: "danger" });
    } finally {
      setLoading(false);
    }
  };

  const tone = (score: number) => (score >= 70 ? "critical" : score >= 45 ? "high" : score >= 25 ? "medium" : "low");
  const severityIcon = (severity: string) =>
    severity === "high" || severity === "critical" ? (
      <AlertTriangle size={16} />
    ) : (
      <ShieldCheck size={16} />
    );

  return (
    <div className="page-stack">
      <PageHeader
        eyebrow="Email & URL Security"
        title="Phishing Identifier"
        description="Paste a suspicious email or message, detect emails/URLs, and get a precise risk verdict with indicators."
      />

      <div className="phishing-grid">
        <section className="card phishing-panel">
          <div className="phishing-panel-head">
            <div>
              <div className="card-eyebrow"><MailWarning size={14} /> Analyze message</div>
              <h2>Input</h2>
            </div>
            <span className="pill pill-neutral">{preview.emails.length + preview.urls.length} detected</span>
          </div>

          <label className="field">
            <span>Email or message text</span>
            <textarea
              className="phishing-textarea"
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste suspicious email content, headers, or message here..."
            />
          </label>

          <label className="field">
            <span>URL (optional)</span>
            <input
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://suspicious-example.com/login"
            />
          </label>

          <div className="phishing-preview">
            <div className="phishing-preview-block">
              <span className="phishing-preview-label"><Mail size={14} /> Emails found</span>
              {preview.emails.length ? preview.emails.map((item) => <code key={item}>{item}</code>) : <p>None detected yet.</p>}
            </div>
            <div className="phishing-preview-block">
              <span className="phishing-preview-label"><Link2 size={14} /> URLs found</span>
              {preview.urls.length ? preview.urls.map((item) => <code key={item}>{item}</code>) : <p>None detected yet.</p>}
            </div>
          </div>

          <Button variant="primary" onClick={() => void analyze()} loading={loading} icon={<ShieldAlert size={16} />}>
            {loading ? "Analyzing..." : "Analyze for phishing"}
          </Button>
        </section>

        <section className="card phishing-panel">
          <div className="phishing-panel-head">
            <div>
              <div className="card-eyebrow"><ShieldCheck size={14} /> Verdict</div>
              <h2>Analysis result</h2>
            </div>
          </div>

          {!result ? (
            <div className="phishing-empty">
              <MailWarning size={42} />
              <p>Paste content or a URL to see parsed indicators and risk verdict.</p>
            </div>
          ) : (
            <div className="phishing-result">
              <div className={`phishing-verdict is-${tone(result.score)}`}>
                <span className="phishing-verdict-icon">{result.score >= 45 ? <ShieldAlert size={28} /> : <ShieldCheck size={28} />}</span>
                <div>
                  <strong>{result.verdict}</strong>
                  <span>Risk score {result.score}/100 · {result.riskLevel}</span>
                </div>
              </div>

              <div className="phishing-summary">
                <div><span>Emails</span><strong>{result.summary.emails}</strong></div>
                <div><span>URLs</span><strong>{result.summary.urls}</strong></div>
                <div><span>Indicators</span><strong>{result.summary.indicators}</strong></div>
                <div><span>High severity</span><strong>{result.summary.highSeverity}</strong></div>
              </div>

              <div className="phishing-section">
                <h3>Detected items</h3>
                <div className="phishing-indicators">
                  {result.indicators.length === 0 ? <p className="phishing-muted">No parsed indicators.</p> : result.indicators.map((item, i) => (
                    <article className={`phishing-indicator is-${item.severity}`} key={`${item.value}-${i}`}>
                      <div className="phishing-indicator-head">
                        <span className="phishing-indicator-kind">{item.kind}</span>
                        <span className={`pill pill-${item.severity === "high" ? "critical" : item.severity === "medium" ? "high" : "neutral"}`}>{item.severity}</span>
                      </div>
                      <code>{item.value}</code>
                      <ul>{item.reasons.map((reason) => <li key={reason}>{reason}</li>)}</ul>
                    </article>
                  ))}
                </div>
              </div>

              <div className="phishing-section">
                <h3>Findings</h3>
                <div className="phishing-findings">
                  {result.findings.length === 0 ? <p className="phishing-muted">No obvious indicators detected.</p> : result.findings.map((f, i) => (
                    <div className="phishing-finding" key={`${f.type}-${i}`}>
                      <span className={`phishing-finding-icon is-${f.severity}`}>{severityIcon(f.severity)}</span>
                      <div><strong>{f.type} · {f.severity}</strong><p>{f.detail}</p></div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="phishing-section">
                <h3>Recommendations</h3>
                <div className="phishing-recommendations">
                  {result.recommendations.map((r) => (
                    <div className="phishing-recommendation" key={r}><CheckCircle2 size={15} /><span>{r}</span></div>
                  ))}
                </div>
              </div>

              <div className="phishing-section">
                <h3><Globe size={14} /> Parsed URLs</h3>
                <div className="phishing-preview-block">
                  {result.urls.length ? result.urls.map((item) => <code key={item}>{item}</code>) : <p className="phishing-muted">No URLs parsed.</p>}
                </div>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
