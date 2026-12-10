import { useCallback, useEffect, useMemo, useState } from "react";
import { History, LockKeyhole, RefreshCw } from "lucide-react";
import { api, type ApiAuditEntry } from "../lib/api";
import { clearAdminVaultCode, getAdminVaultCode } from "../lib/auth";
import { PageHeader } from "../components/ui/PageHeader";
import { Button } from "../components/ui/Button";
import { EmptyState } from "../components/ui/EmptyState";
import { AdminVaultGate } from "../components/AdminVaultGate";
import { useToast } from "../components/ui/Toaster";

export function Audit() {
  const [items, setItems] = useState<ApiAuditEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [loginOnly, setLoginOnly] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);
  const [vaultCode, setVaultCode] = useState(getAdminVaultCode);
  const [gateOpen, setGateOpen] = useState(() => !getAdminVaultCode());
  const toast = useToast();

  const load = useCallback(async () => {
    if (!vaultCode) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const result = await api.audit(undefined, vaultCode);
      setItems(result.items);
    } catch {
      clearAdminVaultCode();
      setVaultCode(null);
      setGateOpen(true);
      setItems([]);
      setError("Vault code expired or is invalid. Unlock again to continue.");
    } finally {
      setLoading(false);
    }
  }, [vaultCode]);

  useEffect(() => {
    void load();
  }, [load, reloadKey]);

  const visibleItems = useMemo(
    () => (loginOnly ? items.filter((entry) => entry.action.startsWith("auth.")) : items),
    [items, loginOnly],
  );

  const onUnlocked = () => {
    setVaultCode(getAdminVaultCode());
    setGateOpen(false);
    setError("");
    setReloadKey((value) => value + 1);
  };

  return (
    <div className="page-stack">
      <PageHeader
        eyebrow="Admin"
        title="Login & audit records"
        description="Restricted to admins. Review account, project, report, and assistant activity."
        actions={
          vaultCode ? (
            <div className="head-actions">
              <Button
                variant={loginOnly ? "primary" : "ghost"}
                size="sm"
                onClick={() => setLoginOnly(true)}
              >
                Logins only
              </Button>
              <Button
                variant={!loginOnly ? "primary" : "ghost"}
                size="sm"
                onClick={() => setLoginOnly(false)}
              >
                All records
              </Button>
              <Button
                icon={<RefreshCw size={16} />}
                loading={loading}
                onClick={() => setReloadKey((value) => value + 1)}
              >
                {loading ? "Refreshing..." : "Refresh"}
              </Button>
            </div>
          ) : undefined
        }
      />

      {error && <div className="inline-error">{error}</div>}

      {!vaultCode ? (
        <div className="card audit-locked">
          <span className="audit-locked-icon"><LockKeyhole size={26} /></span>
          <h2>Vault locked</h2>
          <p>Enter the base64 admin access word to view login and audit records.</p>
          <Button variant="primary" icon={<LockKeyhole size={16} />} onClick={() => setGateOpen(true)}>
            Unlock vault
          </Button>
        </div>
      ) : loading ? (
        <div className="card audit-loading">Loading activity...</div>
      ) : visibleItems.length === 0 ? (
        <EmptyState
          icon={History}
          title="No records found"
          description={loginOnly ? "No login events have been recorded yet." : "Actions you take will appear here."}
        />
      ) : (
        <>
          <div className="card audit-table">
            <div className="audit-row audit-head">
              <span>Action</span>
              <span>Actor</span>
              <span>Target</span>
              <span>When</span>
            </div>
            {visibleItems.map((entry) => (
              <div className="audit-row" key={entry.id}>
                <strong>{entry.action}</strong>
                <span>{entry.actorEmail || "System"}</span>
                <span>{entry.targetType ? `${entry.targetType}${entry.targetId ? ` · ${entry.targetId.slice(0, 8)}` : ""}` : "—"}</span>
                <span>{new Date(entry.createdAt).toLocaleString()}</span>
              </div>
            ))}
          </div>
          <div className="audit-note">
            <span>{visibleItems.length} recent events</span>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => toast({ title: "Audit events are append-only for this workspace.", tone: "info" })}
            >
              Learn more
            </button>
          </div>
        </>
      )}

      <AdminVaultGate
        open={gateOpen}
        onClose={() => setGateOpen(false)}
        onUnlocked={onUnlocked}
      />
    </div>
  );
}
