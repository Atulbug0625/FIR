import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  UploadCloud, 
  ShieldCheck, 
  AlertTriangle, 
  XOctagon, 
  Download, 
  User, 
  MapPin, 
  Calendar, 
  FileText, 
  Layers, 
  Phone, 
  Hash, 
  ArrowRight,
  RefreshCw,
  Eye,
  EyeOff
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/api/v1';

export default function FIRDetail() {
  const [caseId, setCaseId] = useState("CASE-2026-001");
  const [entities, setEntities] = useState<any>(null);
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [ocrMethod, setOcrMethod] = useState("");
  const [charsExtracted, setCharsExtracted] = useState<number | null>(null);
  const [showRawOcr, setShowRawOcr] = useState(false);
  
  // UI feedback states
  const [errorMsg, setErrorMsg] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  const loadEntities = async (idToLoad: string) => {
    setLoading(true);
    setErrorMsg("");
    try {
      const response = await axios.get(`${API_BASE_URL}/cases/${idToLoad}/entities`);
      setEntities(response.data);
      setSuccessMsg("Case details loaded successfully.");
      setTimeout(() => setSuccessMsg(""), 3000);
    } catch (err: any) {
      console.error(err);
      setEntities(null);
      setErrorMsg(err.response?.data?.detail || "No details found for this Case ID. Please upload an FIR first.");
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
      setErrorMsg("");
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setErrorMsg("Please choose a PDF file to upload.");
      return;
    }

    setLoading(true);
    setErrorMsg("");
    setSuccessMsg("");
    
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await axios.post(`${API_BASE_URL}/cases/${caseId}/upload/fir`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setSuccessMsg("FIR uploaded, OCR completed, and entities verified!");
      setOcrMethod(res.data.method);
      setCharsExtracted(res.data.chars_extracted);
      
      // Reload entities for the case
      await loadEntities(caseId);
    } catch (err: any) {
      console.error(err);
      setErrorMsg(err.response?.data?.detail || "Upload or analysis failed. Verify backend services are running.");
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = () => {
    if (!caseId) return;
    window.open(`${API_BASE_URL}/cases/${caseId}/report`, '_blank');
  };

  // Helper to color validation severity
  const getSeverityStyles = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return {
          bg: 'var(--color-critical-bg)',
          border: 'var(--color-critical-border)',
          text: 'var(--color-critical-text)',
          icon: <XOctagon className="w-5 h-5" />
        };
      case 'warning':
        return {
          bg: 'var(--color-warning-bg)',
          border: 'var(--color-warning-border)',
          text: 'var(--color-warning-text)',
          icon: <AlertTriangle className="w-5 h-5" />
        };
      default:
        return {
          bg: 'var(--color-success-bg)',
          border: 'var(--color-success-border)',
          text: 'var(--color-success-text)',
          icon: <ShieldCheck className="w-5 h-5" />
        };
    }
  };

  return (
    <div className="container">
      {/* HEADER SECTION */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2.5rem' }}>
        <div>
          <h1 style={{ fontSize: '2.2rem', fontWeight: 800, letterSpacing: '-0.05em', color: '#ffffff', marginBottom: '0.25rem' }}>
            FIR Analyzer &amp; BNS Legal Validator
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '1rem' }}>
            Automated PDF extraction pipeline with Tesseract OCR, spaCy NER, and BNS Section Verification
          </p>
        </div>
        
        {/* Case ID selector & reloader */}
        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <div style={{ display: 'flex', flexDirection: 'column' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem', fontWeight: 600 }}>CASE REFERENCE ID</label>
            <input 
              type="text" 
              value={caseId}
              onChange={(e) => setCaseId(e.target.value.toUpperCase())}
              className="input-text"
              style={{ width: '180px', letterSpacing: '0.05em', fontWeight: 600 }}
            />
          </div>
          <button 
            onClick={() => loadEntities(caseId)}
            className="btn-secondary"
            style={{ marginTop: '1.25rem', padding: '0.75rem' }}
            title="Load Case Data"
            disabled={loading}
          >
            <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </header>

      {/* SYSTEM STATE ALERTS */}
      {errorMsg && (
        <div className="card" style={{ background: 'var(--color-critical-bg)', borderColor: 'var(--color-critical-border)', color: 'var(--color-critical-text)', marginBottom: '1.5rem', display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <XOctagon />
          <div>
            <strong style={{ display: 'block', fontSize: '0.95rem' }}>System Error / Alert</strong>
            <span style={{ fontSize: '0.85rem' }}>{errorMsg}</span>
          </div>
        </div>
      )}

      {successMsg && (
        <div className="card" style={{ background: 'var(--color-success-bg)', borderColor: 'var(--color-success-border)', color: 'var(--color-success-text)', marginBottom: '1.5rem', display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <ShieldCheck />
          <div>
            <strong style={{ display: 'block', fontSize: '0.95rem' }}>Pipeline Active</strong>
            <span style={{ fontSize: '0.85rem' }}>{successMsg}</span>
          </div>
        </div>
      )}

      {/* DASHBOARD GRID */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(12, 1fr)', gap: '1.75rem' }}>
        
        {/* LEFT COLUMN: UPLOAD & INCIDENT PARAMETERS */}
        <div style={{ gridColumn: 'span 4', display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          
          {/* UPLOAD CASE CARD */}
          <div className="card" style={{ background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.8) 100%)' }}>
            <h2 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <UploadCloud className="text-indigo-400" /> Upload FIR PDF
            </h2>
            <form onSubmit={handleUpload} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div 
                style={{ 
                  border: '2px dashed rgba(99, 102, 241, 0.25)', 
                  borderRadius: '12px', 
                  padding: '1.5rem 1rem', 
                  textAlign: 'center',
                  cursor: 'pointer',
                  background: 'rgba(15, 23, 42, 0.4)',
                  transition: 'border-color 0.2s',
                  position: 'relative'
                }}
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault();
                  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
                    setFile(e.dataTransfer.files[0]);
                  }
                }}
              >
                <input 
                  type="file" 
                  accept="application/pdf"
                  onChange={handleFileChange}
                  style={{ opacity: 0, position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, cursor: 'pointer' }}
                />
                <UploadCloud style={{ margin: '0 auto 0.75rem', width: '2.5rem', height: '2.5rem', color: 'var(--text-secondary)' }} />
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                  {file ? `Selected: ${file.name}` : "Drag & drop FIR PDF here or click to browse"}
                </p>
                <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                  Supports digital PDFs and scanned copies
                </p>
              </div>

              <button 
                type="submit" 
                className="btn-primary" 
                style={{ width: '100%', justifyContent: 'center' }}
                disabled={loading || !file}
              >
                {loading ? (
                  <>
                    <RefreshCw className="animate-spin w-4 h-4" /> Analyzing FIR...
                  </>
                ) : (
                  <>
                    Analyze FIR <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            </form>

            {ocrMethod && (
              <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid var(--border-color)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                  <span>OCR Engine:</span>
                  <strong style={{ color: 'var(--color-primary)' }}>{ocrMethod.toUpperCase()}</strong>
                </div>
                {charsExtracted !== null && (
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span>Characters Extracted:</span>
                    <strong style={{ color: 'var(--text-primary)' }}>{charsExtracted}</strong>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* INCIDENT DETAILS */}
          {entities && (
            <div className="card">
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Calendar className="text-indigo-400 w-5 h-5" /> Occurrence of Offense
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                  <Calendar className="w-4 h-4 text-slate-400" style={{ marginTop: '0.15rem' }} />
                  <div>
                    <label style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block', fontWeight: 600 }}>DATE OF INCIDENT</label>
                    <span style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: 500 }}>
                      {entities.incident?.date || "N/A"}
                    </span>
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                  <FileText className="w-4 h-4 text-slate-400" style={{ marginTop: '0.15rem' }} />
                  <div>
                    <label style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block', fontWeight: 600 }}>TIME OF INCIDENT</label>
                    <span style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: 500 }}>
                      {entities.incident?.time || "N/A"} Hrs
                    </span>
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                  <MapPin className="w-4 h-4 text-slate-400" style={{ marginTop: '0.15rem' }} />
                  <div>
                    <label style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block', fontWeight: 600 }}>PLACE OF OCCURRENCE</label>
                    <span style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: 500 }}>
                      {entities.incident?.place || "N/A"}
                    </span>
                  </div>
                </div>

                <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '0.75rem', marginTop: '0.25rem', display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>P.S.:</span>{' '}
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.ps || "N/A"}</strong>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>District:</span>{' '}
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.district || "N/A"}</strong>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* RIGHT COLUMN: MAIN ENTITY ANALYSIS & BNS SECTIONS */}
        <div style={{ gridColumn: 'span 8', display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          
          {entities ? (
            <>
              {/* COMPLAINANT & ACCUSED DUAL CARDS */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                {/* Complainant Card */}
                <div className="card">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <User className="text-emerald-400 w-5 h-5" /> Complainant Details
                    </h3>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', fontSize: '0.9rem' }}>
                    <div>
                      <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>NAME</span>
                      <strong style={{ color: 'var(--text-primary)', fontSize: '1rem' }}>{entities.complainant?.name || "N/A"}</strong>
                    </div>
                    <div>
                      <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>RELATION</span>
                      <span>{entities.complainant?.relation || "N/A"}</span>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.2rem' }}>
                      <div>
                        <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>AGE</span>
                        <span>{entities.complainant?.age ? `${entities.complainant.age} Years` : "N/A"}</span>
                      </div>
                      <div>
                        <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>CONTACT PHONE</span>
                        <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                          <Phone className="w-3.5 h-3.5 text-emerald-400" /> {entities.complainant?.phone || "N/A"}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Accused Card */}
                <div className="card">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <User className="text-rose-400 w-5 h-5" /> Accused Details
                    </h3>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', fontSize: '0.9rem' }}>
                    <div>
                      <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>NAME</span>
                      <strong style={{ color: 'var(--text-primary)', fontSize: '1rem' }}>{entities.accused?.name || "N/A"}</strong>
                    </div>
                    <div>
                      <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>RELATION</span>
                      <span>{entities.accused?.relation || "N/A"}</span>
                    </div>
                    <div>
                      <span style={{ color: 'var(--text-muted)', display: 'block', fontSize: '0.75rem', fontWeight: 600 }}>RESIDENTIAL ADDRESS</span>
                      <span style={{ fontSize: '0.85rem', display: 'block', lineHeight: '1.3' }}>{entities.accused?.address || "N/A"}</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* LEGAL & BNS SECTIONS VALIDATION CONTAINER */}
              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.75rem' }}>
                  <div>
                    <h3 style={{ fontSize: '1.2rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <Layers className="text-indigo-400" /> BNS Statutes &amp; Legal References
                    </h3>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginTop: '0.1rem' }}>
                      Act: <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{entities.legal?.act || "BNS 2023"}</span>
                    </p>
                  </div>
                  
                  {/* Action report download button */}
                  <button onClick={downloadReport} className="btn-primary" style={{ padding: '0.6rem 1.2rem', fontSize: '0.85rem' }}>
                    <Download className="w-4 h-4" /> Download PDF Report
                  </button>
                </div>

                {/* Sub-References: GD, MLC, LC */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '1.5rem', background: 'rgba(15, 23, 42, 0.4)', padding: '0.75rem', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                  <div>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: 600, display: 'block' }}>GD ENTRY NO.</label>
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.legal?.gd_entry || "N/A"}</strong>
                  </div>
                  <div>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: 600, display: 'block' }}>MLC REFERENCE</label>
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.legal?.mlc_number || "N/A"}</strong>
                  </div>
                  <div>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: 600, display: 'block' }}>PRIOR COMPLAINT (LC)</label>
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.legal?.prior_lc || "N/A"}</strong>
                  </div>
                  <div>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontWeight: 600, display: 'block' }}>ASSIGNED BEAT NO.</label>
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.legal?.beat_number || "NA"}</strong>
                  </div>
                </div>

                {/* IO Details Bar */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(99, 102, 241, 0.05)', border: '1px solid rgba(99, 102, 241, 0.15)', borderRadius: '10px', padding: '0.75rem 1rem', marginBottom: '1.5rem', fontSize: '0.85rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <div style={{ padding: '0.35rem', background: 'var(--color-primary)', borderRadius: '6px' }}>
                      <User className="w-4 h-4 text-white" />
                    </div>
                    <div>
                      <span style={{ color: 'var(--text-muted)', fontSize: '0.7rem', display: 'block', fontWeight: 600 }}>INVESTIGATING OFFICER (I.O.)</span>
                      <strong style={{ color: '#ffffff' }}>
                        {entities.io?.rank} {entities.io?.name}
                      </strong>
                    </div>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.7rem', display: 'block', fontWeight: 600, textAlign: 'right' }}>BADGE NUMBER</span>
                    <strong style={{ color: 'var(--text-primary)' }}>{entities.io?.badge}</strong>
                  </div>
                </div>

                {/* VALIDATION RESULTS LIST */}
                <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.75rem', color: 'var(--text-primary)' }}>BNS Validation Verifications</h4>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {entities.legal?.validation && entities.legal.validation.length > 0 ? (
                    entities.legal.validation.map((v: any, index: number) => {
                      const sevStyle = getSeverityStyles(v.severity);
                      return (
                        <div 
                          key={index} 
                          style={{ 
                            background: sevStyle.bg, 
                            borderLeft: `4px solid ${v.severity.toLowerCase() === 'critical' ? 'var(--color-critical)' : v.severity.toLowerCase() === 'warning' ? 'var(--color-warning)' : 'var(--color-success)'}`,
                            borderColor: sevStyle.border,
                            borderRadius: '0 8px 8px 0',
                            padding: '1rem',
                            display: 'flex',
                            gap: '0.75rem',
                            alignItems: 'flex-start'
                          }}
                        >
                          <div style={{ color: sevStyle.text, marginTop: '0.1rem' }}>
                            {sevStyle.icon}
                          </div>
                          <div style={{ flex: 1 }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                              <strong style={{ fontSize: '0.95rem', color: 'var(--text-primary)' }}>
                                Section {v.section}
                              </strong>
                              <span style={{ 
                                fontSize: '0.7rem', 
                                padding: '0.15rem 0.5rem', 
                                borderRadius: '20px', 
                                background: 'rgba(255,255,255,0.06)',
                                border: '1px solid rgba(255,255,255,0.1)',
                                color: sevStyle.text, 
                                fontWeight: 700,
                                letterSpacing: '0.05em'
                              }}>
                                {v.severity.toUpperCase()}
                              </span>
                            </div>
                            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '0.25rem', lineHeight: '1.4' }}>
                              {v.message}
                            </p>
                          </div>
                        </div>
                      );
                    })
                  ) : (
                    <div style={{ padding: '1rem', textAlign: 'center', background: 'rgba(255,255,255,0.02)', border: '1px dashed var(--border-color)', borderRadius: '8px', color: 'var(--text-muted)' }}>
                      No statutes or sections detected to validate.
                    </div>
                  )}
                </div>
              </div>

              {/* RAW OCR VIEWER ACCORDION */}
              <div className="card">
                <button 
                  onClick={() => setShowRawOcr(!showRawOcr)} 
                  style={{ 
                    background: 'none', 
                    border: 'none', 
                    color: '#ffffff', 
                    width: '100%', 
                    display: 'flex', 
                    justifyContent: 'space-between', 
                    alignItems: 'center', 
                    cursor: 'pointer',
                    fontSize: '1rem',
                    fontWeight: 700
                  }}
                >
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <FileText className="text-indigo-400 w-5 h-5" /> View OCR Raw Text Output
                  </span>
                  {showRawOcr ? <EyeOff className="w-5 h-5 text-slate-400" /> : <Eye className="w-5 h-5 text-slate-400" />}
                </button>

                {showRawOcr && (
                  <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid var(--border-color)' }}>
                    <pre style={{ 
                      background: 'rgba(15, 23, 42, 0.7)', 
                      padding: '1rem', 
                      borderRadius: '8px', 
                      overflowX: 'auto',
                      maxHeight: '300px',
                      overflowY: 'auto',
                      fontSize: '0.8rem',
                      fontFamily: 'monospace',
                      color: 'var(--text-secondary)',
                      lineHeight: '1.5',
                      whiteSpace: 'pre-wrap'
                    }}>
                      {entities.ocr_text || "No text available or text extraction failed."}
                    </pre>
                  </div>
                )}
              </div>
            </>
          ) : (
            <div 
              className="card" 
              style={{ 
                height: '100%', 
                display: 'flex', 
                flexDirection: 'column', 
                justifyContent: 'center', 
                alignItems: 'center', 
                padding: '4rem 2rem',
                borderStyle: 'dashed',
                borderWidth: '2px',
                borderColor: 'var(--border-color)'
              }}
            >
              <FileText style={{ width: '4rem', height: '4rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }} />
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>
                No Active Case Analyzed
              </h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', textAlign: 'center', maxWidth: '400px', marginBottom: '1.5rem' }}>
                To view BNS validation results and complainant profiles, enter a Case Reference ID and upload a scanned or digital FIR PDF file.
              </p>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <button onClick={() => setCaseId("CASE-2026-001")} className="btn-secondary" style={{ fontSize: '0.85rem' }}>
                  Load Demo Case ID
                </button>
              </div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
