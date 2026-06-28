import { useEffect, useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../api";

function formatMoney(value) {
  if (value === null || value === undefined) return null;
  return `$${Number(value).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
}

function formatPercent(value) {
  if (value === null || value === undefined) return null;
  return `${Number(value)}%`;
}

function Chip({ value }) {
  if (value === null || value === undefined || value === "") {
    return <span className="ledger-chip empty">—</span>;
  }
  return <span className="ledger-chip">{value}</span>;
}

function DocumentRow({ doc, token }) {
  const [expanded, setExpanded] = useState(false);
  const [fields, setFields] = useState(null);
  const [loadingFields, setLoadingFields] = useState(false);
  const [fieldsError, setFieldsError] = useState(null);
  const navigate = useNavigate();

  async function toggleExpand() {
    if (!expanded && fields === null) {
      setLoadingFields(true);
      setFieldsError(null);
      try {
        const data = await api.getFields(token, doc.id);
        setFields(data);
      } catch (err) {
        setFieldsError(err.message);
      } finally {
        setLoadingFields(false);
      }
    }
    setExpanded((v) => !v);
  }

  return (
    <div className="card">
      <div className="doc-row">
        <div className="doc-row-main">
          <span className="doc-name">{doc.filename}</span>
          <span className="doc-meta">
            <span className="doc-ref">DOC-{String(doc.id).padStart(4, "0")}</span>
            <span className="doc-ref">{doc.chunk_count} chunks</span>
            <span className="doc-ref">{doc.char_count.toLocaleString()} chars</span>
          </span>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn btn-ghost" onClick={toggleExpand}>
            {expanded ? "Hide fields" : "View fields"}
          </button>
          <button className="btn btn-primary" onClick={() => navigate("/chat", { state: { documentId: doc.id } })}>
            Ask about this
          </button>
        </div>
      </div>

      {expanded && (
        <div style={{ padding: "0 16px 16px" }}>
          {loadingFields && <div className="doc-ref">Loading extracted fields…</div>}
          {fieldsError && <div className="auth-error" style={{ marginTop: 8 }}>{fieldsError}</div>}
          {fields && (
            <div className="fields-grid">
              <div>
                <div className="field-label">Fund name</div>
                <Chip value={fields.fund_name} />
              </div>
              <div>
                <div className="field-label">General partner</div>
                <Chip value={fields.gp_name} />
              </div>
              <div>
                <div className="field-label">Commitment amount</div>
                <Chip value={formatMoney(fields.commitment_amount)} />
              </div>
              <div>
                <div className="field-label">Management fee</div>
                <Chip value={formatPercent(fields.fee_percent)} />
              </div>
              <div>
                <div className="field-label">Capital called to date</div>
                <Chip value={formatMoney(fields.capital_called_amount)} />
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function DocumentsPage() {
  const { token } = useAuth();
  const [docs, setDocs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  const loadDocs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listDocuments(token);
      setDocs(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => { loadDocs(); }, [loadDocs]);

  async function handleFileChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setUploadError(null);
    try {
      await api.uploadDocument(token, file);
      await loadDocs();
    } catch (err) {
      setUploadError(err.message);
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">Documents</h1>
      <p className="page-subtitle">
        Upload an LPA, PPM, or capital call notice. Each one gets chunked, embedded, and
        scanned for structured fund terms.
      </p>

      <div className="upload-zone">
        <div>Drop a fund document here, or choose a file (PDF only).</div>
        <input type="file" accept="application/pdf" onChange={handleFileChange} disabled={uploading} />
        {uploading && <div style={{ marginTop: 10, fontSize: 13 }}><span className="spinner" /> Processing — extracting text, embedding, and pulling structured fields…</div>}
        {uploadError && <div className="auth-error" style={{ marginTop: 10 }}>{uploadError}</div>}
      </div>

      {loading && <div className="doc-ref">Loading documents…</div>}
      {error && <div className="auth-error">{error}</div>}

      {!loading && !error && docs.length === 0 && (
        <div className="card empty-state">
          <div className="empty-state-title">No documents yet</div>
          <div>Upload your first fund document above to get started.</div>
        </div>
      )}

      <div className="doc-list">
        {docs.map((doc) => (
          <DocumentRow key={doc.id} doc={doc} token={token} />
        ))}
      </div>
    </div>
  );
}
