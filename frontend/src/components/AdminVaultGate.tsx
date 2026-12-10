import { useState, type FormEvent } from "react";
import { ShieldCheck } from "lucide-react";
import { Button } from "./ui/Button";
import { Field } from "./ui/Field";
import { Modal } from "./ui/Modal";
import { api } from "../lib/api";
import { saveAdminVaultCode } from "../lib/auth";

interface AdminVaultGateProps {
  open: boolean;
  onClose: () => void;
  onUnlocked: () => void;
}

export function AdminVaultGate({ open, onClose, onUnlocked }: AdminVaultGateProps) {
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [checking, setChecking] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (checking || !code.trim()) return;
    setChecking(true);
    setError("");
    try {
      await api.verifyAuditCode(code.trim());
      saveAdminVaultCode(code.trim());
      setCode("");
      onUnlocked();
      onClose();
    } catch {
      setError("Incorrect admin access word. Access denied.");
    } finally {
      setChecking(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Admin vault"
      eyebrow="Restricted access"
      footer={
        <>
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button
            variant="primary"
            type="submit"
            form="admin-vault-form"
            loading={checking}
            icon={<ShieldCheck size={15} />}
          >
            {checking ? "Verifying..." : "Unlock records"}
          </Button>
        </>
      }
    >
      <form id="admin-vault-form" className="admin-vault-form" onSubmit={submit}>
        <p className="admin-vault-copy">
          Enter the base64 access word for <strong>REVENTLA</strong> to view login and audit records.
        </p>
        <Field
          label="Base64 admin code"
          htmlFor="admin-vault-code"
          hint="Admin-level access only."
        >
          <input
            id="admin-vault-code"
            type="password"
            value={code}
            onChange={(event) => setCode(event.target.value)}
            placeholder="Base64 access word"
            autoComplete="off"
            autoFocus
          />
        </Field>
        {error && <p className="auth-error" role="alert">{error}</p>}
      </form>
    </Modal>
  );
}
