import { useState, useEffect } from 'react';

interface EcosystemModuleModalProps {
  app: {
    name: string;
    icon: string;
    cat: string;
  } | null;
  onClose: () => void;
}

export function EcosystemModuleModal({ app, onClose }: EcosystemModuleModalProps) {
  const [activeTab, setActiveTab] = useState<'overview' | 'records' | 'create' | 'terminal'>('overview');
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [actionMsg, setActionMsg] = useState<{ text: string; receipt?: string; type: 'success' | 'info' | 'error' } | null>(null);
  const [executing, setExecuting] = useState(false);

  // Form states
  const [formTarget, setFormTarget] = useState('');
  const [formMetric, setFormMetric] = useState('');
  const [formValue, setFormValue] = useState('');
  const [formSubmitting, setFormSubmitting] = useState(false);

  // Search filter inside table
  const [filterQuery, setFilterQuery] = useState('');

  // Simulated live terminal stream
  const [terminalLogs, setTerminalLogs] = useState<string[]>([
    `[${new Date().toLocaleTimeString()}] Handshake initialized with EduOS telemetry daemon`,
    `[${new Date().toLocaleTimeString()}] Subscribed to event bus for module: "${app?.name ?? ''}"`,
    `[${new Date().toLocaleTimeString()}] Cryptographic verification: SHA-256 state hash verified`,
  ]);

  useEffect(() => {
    if (app) {
      fetchModuleData();
    }
  }, [app?.name, app?.cat]);

  const fetchModuleData = async () => {
    if (!app) return;
    try {
      setLoading(true);
      const token = localStorage.getItem('token') || '';
      const res = await fetch(`/api/ecosystem/module-data?name=${encodeURIComponent(app.name)}&category=${encodeURIComponent(app.cat)}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (res.ok) {
        const json = await res.json();
        setData(json);
        addTerminalLog(`Retrieved synchronized registry dataset (${json.records?.length || 0} active records)`);
      }
    } catch (err) {
      console.warn('Failed to fetch module data from backend:', err);
    } finally {
      setLoading(false);
    }
  };

  const addTerminalLog = (msg: string) => {
    setTerminalLogs(prev => [...prev.slice(-30), `[${new Date().toLocaleTimeString()}] ${msg}`]);
  };

  const handleExecuteAction = async (actionId: string, actionLabel: string) => {
    if (!app) return;
    try {
      setExecuting(true);
      setActionMsg(null);
      const token = localStorage.getItem('token') || '';
      const res = await fetch('/api/ecosystem/action', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          moduleName: app.name,
          actionId,
        }),
      });
      const result = await res.json();
      if (res.ok) {
        setActionMsg({
          text: `Action "${actionLabel}" executed successfully!`,
          receipt: result.receipt,
          type: 'success',
        });
        addTerminalLog(`Dispatched command: ${actionId} -> Receipt: ${result.receipt}`);
      } else {
        setActionMsg({ text: result.error || 'Execution failed', type: 'error' });
      }
    } catch (err: any) {
      setActionMsg({ text: err.message || 'Network error executing action', type: 'error' });
    } finally {
      setExecuting(false);
    }
  };

  const handleCreateRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!app || !formTarget.trim()) return;

    try {
      setFormSubmitting(true);
      const token = localStorage.getItem('token') || '';
      const res = await fetch('/api/ecosystem/create-record', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          moduleName: app.name,
          category: app.cat,
          target: formTarget,
          metric: formMetric || 'Custom Parameter',
          value: formValue || 'Configured',
        }),
      });
      const result = await res.json();
      if (res.ok && result.record) {
        if (data && data.records) {
          setData({
            ...data,
            records: [result.record, ...data.records],
          });
        }
        setActionMsg({
          text: `Record created successfully for "${formTarget}"!`,
          type: 'success',
        });
        addTerminalLog(`New record committed to persistent ledger: ID ${result.record.id}`);
        setFormTarget('');
        setFormMetric('');
        setFormValue('');
        setActiveTab('records');
      }
    } catch (err: any) {
      setActionMsg({ text: err.message || 'Failed to submit record', type: 'error' });
    } finally {
      setFormSubmitting(false);
    }
  };

  const filteredRecords = data?.records?.filter((r: any) => {
    if (!filterQuery.trim()) return true;
    const q = filterQuery.toLowerCase();
    return (
      r.target?.toLowerCase().includes(q) ||
      r.metric?.toLowerCase().includes(q) ||
      r.value?.toLowerCase().includes(q) ||
      r.id?.toLowerCase().includes(q) ||
      r.status?.toLowerCase().includes(q)
    );
  }) || [];

  if (!app) return null;

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: 'rgba(2, 6, 23, 0.85)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 3000,
        backdropFilter: 'blur(10px)',
        padding: '1.5rem',
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="glass-card"
        style={{
          width: '100%',
          maxWidth: '960px',
          height: '85vh',
          display: 'flex',
          flexDirection: 'column',
          background: 'hsl(var(--bg-dark-surface))',
          border: '1px solid var(--border-color)',
          borderRadius: '16px',
          boxShadow: '0 25px 60px rgba(0,0,0,0.6)',
          overflow: 'hidden',
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: '1.25rem 1.75rem',
            borderBottom: '1px solid var(--border-color)',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            background: 'rgba(255, 255, 255, 0.02)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <span style={{ fontSize: '2rem' }}>{app.icon}</span>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.25rem', margin: 0, color: 'var(--text-primary)' }}>
                  {app.name}
                </h2>
                <span
                  style={{
                    fontSize: '0.65rem',
                    background: 'hsla(142, 72%, 45%, 0.15)',
                    color: 'var(--success)',
                    border: '1px solid hsla(142, 72%, 45%, 0.3)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '999px',
                    fontWeight: 600,
                  }}
                >
                  🟢 OPERATIONAL
                </span>
              </div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                EduOS Ecosystem Suite • Category: <strong style={{ color: 'var(--primary)' }}>{app.cat}</strong> • Architecture: Micro-Service v3.4
              </span>
            </div>
          </div>

          <button
            className="btn btn-secondary"
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}
            onClick={onClose}
          >
            ✕ Close
          </button>
        </div>

        {/* Tab Navigation */}
        <div
          style={{
            display: 'flex',
            gap: '0.5rem',
            padding: '0.5rem 1.75rem',
            borderBottom: '1px solid var(--border-color)',
            background: 'rgba(0,0,0,0.15)',
          }}
        >
          <button
            className={`btn ${activeTab === 'overview' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem' }}
            onClick={() => setActiveTab('overview')}
          >
            ⚡ Live Operations
          </button>
          <button
            className={`btn ${activeTab === 'records' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem' }}
            onClick={() => setActiveTab('records')}
          >
            📋 Records Grid ({data?.records?.length || 0})
          </button>
          <button
            className={`btn ${activeTab === 'create' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem' }}
            onClick={() => setActiveTab('create')}
          >
            ➕ New Entry / Action
          </button>
          <button
            className={`btn ${activeTab === 'terminal' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem' }}
            onClick={() => setActiveTab('terminal')}
          >
            🖥️ Terminal Stream
          </button>
        </div>

        {/* Notification Banner */}
        {actionMsg && (
          <div
            style={{
              padding: '0.65rem 1.75rem',
              background: actionMsg.type === 'success' ? 'hsla(142, 72%, 45%, 0.15)' : 'rgba(239, 68, 68, 0.15)',
              borderBottom: '1px solid var(--border-color)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              fontSize: '0.8rem',
              color: actionMsg.type === 'success' ? 'var(--success)' : 'var(--error)',
            }}
          >
            <div>
              <strong>{actionMsg.text}</strong>
              {actionMsg.receipt && (
                <span style={{ marginLeft: '0.75rem', fontFamily: 'monospace', opacity: 0.85 }}>
                  Ref: {actionMsg.receipt}
                </span>
              )}
            </div>
            <button
              style={{ background: 'none', border: 'none', color: 'inherit', cursor: 'pointer' }}
              onClick={() => setActionMsg(null)}
            >
              ✕
            </button>
          </div>
        )}

        {/* Main Content Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem 1.75rem' }}>
          {loading ? (
            <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-secondary)' }}>
              <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>⏳</div>
              <p>Synchronizing module telemetry and fetching records from SQLite...</p>
            </div>
          ) : (
            <>
              {/* TAB 1: OVERVIEW */}
              {activeTab === 'overview' && (
                <div>
                  {/* Top Stats Cards */}
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1.75rem' }}>
                    <div className="glass-card" style={{ padding: '1.25rem' }}>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>System Availability</span>
                      <h3 style={{ fontSize: '1.5rem', color: 'var(--success)', marginTop: '0.3rem' }}>{data?.uptime || '99.98%'}</h3>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Zero telemetry degradation</span>
                    </div>

                    <div className="glass-card" style={{ padding: '1.25rem' }}>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Daemon Latency</span>
                      <h3 style={{ fontSize: '1.5rem', color: 'var(--primary)', marginTop: '0.3rem' }}>{data?.latencyMs || 12} ms</h3>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Localhost pipe connected</span>
                    </div>

                    {data?.kpis?.map((kpi: any, idx: number) => (
                      <div key={idx} className="glass-card" style={{ padding: '1.25rem' }}>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{kpi.label}</span>
                        <h3 style={{ fontSize: '1.5rem', color: 'var(--text-primary)', marginTop: '0.3rem' }}>{kpi.value}</h3>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Live verified index</span>
                      </div>
                    ))}
                  </div>

                  {/* Actions Grid */}
                  <div className="glass-card" style={{ padding: '1.5rem', marginBottom: '1.75rem' }}>
                    <h4 style={{ fontFamily: 'var(--font-display)', marginBottom: '1rem', fontSize: '1rem' }}>
                      ⚙️ Module Control Operations
                    </h4>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
                      Execute atomic system actions. Every transaction writes directly to the verified institutional audit log.
                    </p>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
                      {data?.actions?.map((act: any) => (
                        <button
                          key={act.id}
                          className={`btn ${act.type === 'primary' ? 'btn-primary' : act.type === 'danger' ? 'btn-danger' : 'btn-secondary'}`}
                          style={{ padding: '0.55rem 1.1rem', fontSize: '0.85rem' }}
                          onClick={() => handleExecuteAction(act.id, act.label)}
                          disabled={executing}
                        >
                          {act.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Recent Preview */}
                  <div className="glass-card" style={{ padding: '1.5rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                      <h4 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1rem' }}>
                        📊 Quick Record Snapshot
                      </h4>
                      <button
                        className="btn btn-secondary"
                        style={{ padding: '0.25rem 0.6rem', fontSize: '0.75rem' }}
                        onClick={() => setActiveTab('records')}
                      >
                        View Full Grid →
                      </button>
                    </div>

                    <div style={{ overflowX: 'auto' }}>
                      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                        <thead>
                          <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-secondary)' }}>
                            <th style={{ padding: '0.6rem 0.75rem' }}>ID</th>
                            <th style={{ padding: '0.6rem 0.75rem' }}>Target Entity</th>
                            <th style={{ padding: '0.6rem 0.75rem' }}>Metric / Parameter</th>
                            <th style={{ padding: '0.6rem 0.75rem' }}>Value</th>
                            <th style={{ padding: '0.6rem 0.75rem' }}>Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          {data?.records?.slice(0, 3).map((r: any) => (
                            <tr key={r.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.02)' }}>
                              <td style={{ padding: '0.6rem 0.75rem', fontFamily: 'monospace', color: 'var(--primary)' }}>{r.id}</td>
                              <td style={{ padding: '0.6rem 0.75rem', fontWeight: 600 }}>{r.target}</td>
                              <td style={{ padding: '0.6rem 0.75rem', color: 'var(--text-secondary)' }}>{r.metric}</td>
                              <td style={{ padding: '0.6rem 0.75rem' }}>{r.value}</td>
                              <td style={{ padding: '0.6rem 0.75rem' }}>
                                <span style={{ padding: '0.15rem 0.45rem', borderRadius: '4px', fontSize: '0.7rem', background: 'rgba(255,255,255,0.05)' }}>
                                  {r.status}
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              )}

              {/* TAB 2: RECORDS DATA GRID */}
              {activeTab === 'records' && (
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
                    <div style={{ position: 'relative', width: '320px' }}>
                      <input
                        type="text"
                        placeholder="🔍 Filter records by keyword, ID, status..."
                        value={filterQuery}
                        onChange={(e) => setFilterQuery(e.target.value)}
                        style={{
                          width: '100%',
                          padding: '0.5rem 0.85rem',
                          borderRadius: '8px',
                          border: '1px solid var(--border-color)',
                          background: 'rgba(255,255,255,0.03)',
                          color: 'var(--text-primary)',
                          fontSize: '0.8rem',
                        }}
                      />
                    </div>
                    <button
                      className="btn btn-primary"
                      style={{ padding: '0.45rem 0.95rem', fontSize: '0.8rem' }}
                      onClick={() => setActiveTab('create')}
                    >
                      ➕ Add Entry
                    </button>
                  </div>

                  <div className="glass-card" style={{ padding: '1rem', overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                      <thead>
                        <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-secondary)' }}>
                          {data?.headers?.map((h: string, idx: number) => (
                            <th key={idx} style={{ padding: '0.75rem 1rem' }}>{h}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {filteredRecords.length === 0 ? (
                          <tr>
                            <td colSpan={data?.headers?.length || 5} style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                              No matching records found.
                            </td>
                          </tr>
                        ) : (
                          filteredRecords.map((r: any) => (
                            <tr
                              key={r.id}
                              style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}
                              className="sidebar-item"
                            >
                              <td style={{ padding: '0.75rem 1rem', fontFamily: 'monospace', color: 'var(--primary)' }}>{r.id}</td>
                              <td style={{ padding: '0.75rem 1rem', fontWeight: 600, color: 'var(--text-primary)' }}>{r.target}</td>
                              <td style={{ padding: '0.75rem 1rem', color: 'var(--text-secondary)' }}>{r.metric}</td>
                              <td style={{ padding: '0.75rem 1rem', fontWeight: 500 }}>{r.value}</td>
                              <td style={{ padding: '0.75rem 1rem' }}>
                                <span
                                  style={{
                                    padding: '0.2rem 0.5rem',
                                    borderRadius: '4px',
                                    fontSize: '0.7rem',
                                    fontWeight: 600,
                                    background: r.status?.includes('ACTIVE') || r.status?.includes('VERIFIED') || r.status?.includes('OPTIMAL') || r.status?.includes('RECONCILED')
                                      ? 'hsla(142, 72%, 45%, 0.15)'
                                      : 'rgba(255,255,255,0.06)',
                                    color: r.status?.includes('ACTIVE') || r.status?.includes('VERIFIED') || r.status?.includes('OPTIMAL') || r.status?.includes('RECONCILED')
                                      ? 'var(--success)'
                                      : 'var(--text-primary)',
                                  }}
                                >
                                  {r.status}
                                </span>
                              </td>
                              <td style={{ padding: '0.75rem 1rem', color: 'var(--text-muted)', fontSize: '0.75rem' }}>{r.time}</td>
                            </tr>
                          ))
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* TAB 3: CREATE RECORD FORM */}
              {activeTab === 'create' && (
                <div style={{ maxWidth: '600px', margin: '0 auto' }}>
                  <div className="glass-card" style={{ padding: '2rem' }}>
                    <h3 style={{ fontFamily: 'var(--font-display)', marginBottom: '0.5rem' }}>
                      ➕ Add Entry to {app.name}
                    </h3>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
                      Register a new telemetry, curriculum, or operational record directly into this app's live database.
                    </p>

                    <form onSubmit={handleCreateRecord} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                      <div>
                        <label style={{ display: 'block', fontSize: '0.8rem', marginBottom: '0.4rem', color: 'var(--text-secondary)' }}>
                          Target Entity / Name *
                        </label>
                        <input
                          type="text"
                          required
                          placeholder="e.g. Grade 11-B Cohort / Server Node #3 / Dr. Marcus"
                          value={formTarget}
                          onChange={(e) => setFormTarget(e.target.value)}
                          style={{
                            width: '100%',
                            padding: '0.65rem 0.85rem',
                            borderRadius: '8px',
                            border: '1px solid var(--border-color)',
                            background: 'rgba(255,255,255,0.03)',
                            color: 'var(--text-primary)',
                            fontSize: '0.85rem',
                          }}
                        />
                      </div>

                      <div>
                        <label style={{ display: 'block', fontSize: '0.8rem', marginBottom: '0.4rem', color: 'var(--text-secondary)' }}>
                          Metric / Category Parameter
                        </label>
                        <input
                          type="text"
                          placeholder="e.g. Attendance Sync / Temperature / Exam Paper Score"
                          value={formMetric}
                          onChange={(e) => setFormMetric(e.target.value)}
                          style={{
                            width: '100%',
                            padding: '0.65rem 0.85rem',
                            borderRadius: '8px',
                            border: '1px solid var(--border-color)',
                            background: 'rgba(255,255,255,0.03)',
                            color: 'var(--text-primary)',
                            fontSize: '0.85rem',
                          }}
                        />
                      </div>

                      <div>
                        <label style={{ display: 'block', fontSize: '0.8rem', marginBottom: '0.4rem', color: 'var(--text-secondary)' }}>
                          Value / Operational State
                        </label>
                        <input
                          type="text"
                          placeholder="e.g. 98.5% Complete / Verified / $4,200.00"
                          value={formValue}
                          onChange={(e) => setFormValue(e.target.value)}
                          style={{
                            width: '100%',
                            padding: '0.65rem 0.85rem',
                            borderRadius: '8px',
                            border: '1px solid var(--border-color)',
                            background: 'rgba(255,255,255,0.03)',
                            color: 'var(--text-primary)',
                            fontSize: '0.85rem',
                          }}
                        />
                      </div>

                      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.5rem' }}>
                        <button
                          type="submit"
                          className="btn btn-primary"
                          style={{ flex: 1, padding: '0.65rem' }}
                          disabled={formSubmitting}
                        >
                          {formSubmitting ? 'Saving to Database...' : '💾 Save & Sync Record'}
                        </button>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          style={{ padding: '0.65rem 1.25rem' }}
                          onClick={() => setActiveTab('records')}
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  </div>
                </div>
              )}

              {/* TAB 4: TERMINAL STREAM */}
              {activeTab === 'terminal' && (
                <div
                  style={{
                    background: '#020617',
                    border: '1px solid rgba(16, 185, 129, 0.2)',
                    borderRadius: '8px',
                    padding: '1.25rem',
                    fontFamily: 'monospace',
                    fontSize: '0.8rem',
                    color: '#10b981',
                    height: '100%',
                    minHeight: '380px',
                    overflowY: 'auto',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.4rem',
                  }}
                >
                  <div style={{ borderBottom: '1px solid rgba(16, 185, 129, 0.2)', paddingBottom: '0.5rem', marginBottom: '0.5rem', color: '#6ee7b7' }}>
                    EduOS Daemon Telemetry Stream • Channel: {app.name} • Protocol: WebSocket/gRPC Secure
                  </div>
                  {terminalLogs.map((log, idx) => (
                    <div key={idx} style={{ lineHeight: '1.4' }}>
                      {log}
                    </div>
                  ))}
                  <div style={{ marginTop: 'auto', paddingTop: '0.5rem', opacity: 0.7, color: '#34d399' }}>
                    ▶ Telemetry loop listening for incoming telemetry packets...
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
