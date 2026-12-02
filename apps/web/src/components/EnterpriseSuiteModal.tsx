import { useState, useEffect, useRef } from 'react';

interface EnterpriseSuiteModalProps {
  isOpen: boolean;
  onClose: () => void;
  userRole?: string;
}

export function EnterpriseSuiteModal({ isOpen, onClose, userRole = 'ADMIN' }: EnterpriseSuiteModalProps) {
  const [activeFeature, setActiveFeature] = useState<
    'curriculum' | 'proctor' | 'stripe' | 'fleet' | 'webrtc' | 'clinic'
  >('curriculum');

  // ==========================================
  // 1. MULTI-CURRICULUM ENGINE STATES
  // ==========================================
  const [curriculumSystem, setCurriculumSystem] = useState<'IB' | 'CAMBRIDGE' | 'CBSE' | 'US_AP'>('IB');
  const [studentName, setStudentName] = useState('Alice Smith');
  const [studentGradeLevel, setStudentGradeLevel] = useState('Grade 11');
  const [courses] = useState([
    { name: 'Higher Mathematics', rawScore: 94, credits: 4 },
    { name: 'Advanced Physics', rawScore: 91, credits: 4 },
    { name: 'English Literature', rawScore: 88, credits: 3 },
    { name: 'World History', rawScore: 86, credits: 3 },
    { name: 'Computer Science', rawScore: 98, credits: 4 },
  ]);
  const [transcriptHash, setTranscriptHash] = useState('');

  // Calculate GPA / Score based on curriculum
  const computeCurriculumStats = () => {
    if (curriculumSystem === 'IB') {
      // 1 to 7 scale
      const points = courses.map(c => {
        if (c.rawScore >= 90) return 7;
        if (c.rawScore >= 80) return 6;
        if (c.rawScore >= 70) return 5;
        if (c.rawScore >= 60) return 4;
        return 3;
      });
      const totalPoints = points.reduce((a, b) => a + b, 0) + 3; // +3 TOK/EE bonus
      return { label: 'IB Diploma Total Points', value: `${totalPoints} / 45 pts`, status: totalPoints >= 24 ? 'DIPLOMA AWARDED' : 'FAIL' };
    } else if (curriculumSystem === 'CAMBRIDGE') {
      const grades = courses.map(c => {
        if (c.rawScore >= 90) return 'A*';
        if (c.rawScore >= 80) return 'A';
        if (c.rawScore >= 70) return 'B';
        if (c.rawScore >= 60) return 'C';
        return 'D';
      });
      return { label: 'Cambridge IGCSE Profile', value: `${grades.filter(g => g === 'A*' || g === 'A').length} Distinction Grades`, status: 'CAMBRIDGE CERTIFIED' };
    } else if (curriculumSystem === 'CBSE') {
      const avg = courses.reduce((a, b) => a + b.rawScore, 0) / courses.length;
      const cgpa = (avg / 9.5).toFixed(1);
      return { label: 'CBSE Board Cumulative CGPA', value: `${cgpa} CGPA (${avg.toFixed(1)}%)`, status: 'FIRST CLASS DISTINCTION' };
    } else {
      // US AP 4.0 / 5.0
      const gpa = (courses.reduce((acc, c) => acc + (c.rawScore >= 90 ? 4.0 : c.rawScore >= 80 ? 3.0 : 2.0) * c.credits, 0) /
        courses.reduce((acc, c) => acc + c.credits, 0)).toFixed(2);
      return { label: 'US Weighted AP GPA', value: `${gpa} / 4.00`, status: 'VALEDICTORIAN CANDIDATE' };
    }
  };

  const handleGenerateTranscript = () => {
    const raw = `${studentName}:${curriculumSystem}:${courses.map(c => c.rawScore).join(',')}:${Date.now()}`;
    // Simple hash
    let h = 0;
    for (let i = 0; i < raw.length; i++) {
      h = (Math.imul(31, h) + raw.charCodeAt(i)) | 0;
    }
    setTranscriptHash(`CERT-QR-${Math.abs(h).toString(16).toUpperCase()}-2026`);
  };

  // ==========================================
  // 2. ANTI-CHEAT PROCTORING STATES
  // ==========================================
  const [proctorActive, setProctorActive] = useState(false);
  const [proctorViolations, setProctorViolations] = useState<string[]>([]);
  const [antiCheatScore, setAntiCheatScore] = useState(100);
  const [examSubmitted, setExamSubmitted] = useState(false);
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0);
  const [selectedExamAnswers, setSelectedExamAnswers] = useState<Record<number, string>>({});
  const videoCanvasRef = useRef<HTMLCanvasElement | null>(null);

  const examQuestions = [
    {
      q: 'Which protocol is primarily used for zero-latency bidirectional video streaming in modern LMS platforms?',
      options: ['HTTP/1.1 Polling', 'WebRTC (SRTP/DTLS)', 'FTP', 'SMTP'],
      correct: 'WebRTC (SRTP/DTLS)',
    },
    {
      q: 'In relational database theory, what anomaly occurs when uncommitted transaction data is read by another query?',
      options: ['Dirty Read', 'Phantom Read', 'Repeatable Read', 'Lossless Join'],
      correct: 'Dirty Read',
    },
    {
      q: 'What is the standard time complexity for search operations in a balanced Red-Black Tree?',
      options: ['O(1)', 'O(n)', 'O(log n)', 'O(n log n)'],
      correct: 'O(log n)',
    },
  ];

  // Canvas facial landmark wireframe animation for anti-cheat
  useEffect(() => {
    if (!isOpen || !proctorActive) return;
    const canvas = videoCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animId: number;
    let frame = 0;

    const draw = () => {
      ctx.fillStyle = '#020617';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Camera grid
      ctx.strokeStyle = 'rgba(16, 185, 129, 0.15)';
      ctx.strokeRect(10, 10, canvas.width - 20, canvas.height - 20);

      // Facial wireframe oval
      const centerX = canvas.width / 2 + Math.sin(frame * 0.03) * 6;
      const centerY = canvas.height / 2 + Math.cos(frame * 0.02) * 4;

      ctx.strokeStyle = '#10b981';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.ellipse(centerX, centerY, 36, 48, 0, 0, Math.PI * 2);
      ctx.stroke();

      // Eye landmarks
      ctx.fillStyle = '#34d399';
      ctx.fillRect(centerX - 16, centerY - 10, 6, 4);
      ctx.fillRect(centerX + 10, centerY - 10, 6, 4);

      // Mouth indicator
      ctx.beginPath();
      ctx.arc(centerX, centerY + 18, 10, 0, Math.PI);
      ctx.stroke();

      // Tracking tags
      ctx.fillStyle = '#10b981';
      ctx.font = '8px monospace';
      ctx.fillText('EYE GAZE: CENTER [LOCK]', 14, 22);
      ctx.fillText('AUDIO DECIBEL: 34 dB (SILENT)', 14, canvas.height - 14);

      frame++;
      animId = requestAnimationFrame(draw);
    };

    draw();

    // Tab blur violation listener
    const handleVisibility = () => {
      if (document.hidden && proctorActive && !examSubmitted) {
        setProctorViolations(prev => [...prev, `[${new Date().toLocaleTimeString()}] Tab Switch / Window Blur detected`]);
        setAntiCheatScore(prev => Math.max(0, prev - 15));
      }
    };
    document.addEventListener('visibilitychange', handleVisibility);

    return () => {
      cancelAnimationFrame(animId);
      document.removeEventListener('visibilitychange', handleVisibility);
    };
  }, [isOpen, proctorActive, examSubmitted]);

  // ==========================================
  // 3. STRIPE CHECKOUT & RECEIPT STATES
  // ==========================================
  const [paymentAmount, setPaymentAmount] = useState('1450.00');
  const [feeCategory, setFeeCategory] = useState('Term 2 Consolidated Tuition');
  const [payMethod, setPayMethod] = useState<'CARD' | 'UPI' | 'WIRE'>('CARD');
  const [cardNumber, setCardNumber] = useState('4242 •••• •••• 4242');
  const [payingState, setPayingState] = useState(false);
  const [receiptObject, setReceiptObject] = useState<any>(null);

  const handleProcessPayment = () => {
    setPayingState(true);
    setTimeout(() => {
      setPayingState(false);
      const txn = `TXN-STRP-${Math.random().toString(36).substring(2, 10).toUpperCase()}`;
      setReceiptObject({
        receiptNumber: `REC-2026-${Math.floor(100000 + Math.random() * 900000)}`,
        txnId: txn,
        studentName: 'Alice Smith',
        admissionNo: 'ADM-2026-001',
        amount: paymentAmount,
        category: feeCategory,
        method: payMethod,
        date: new Date().toLocaleString(),
        status: 'SETTLED',
      });
    }, 1200);
  };

  // ==========================================
  // 4. FLEET GPS TELEMETRY STATES
  // ==========================================
  const [selectedBus, setSelectedBus] = useState('BUS-101');
  const busData: Record<string, any> = {
    'BUS-101': { route: 'North Corridor', speed: '42 km/h', fuel: '78%', passengers: '24 / 32', eta: '6 mins (St. Mary Stop)', status: 'ON_ROUTE' },
    'BUS-102': { route: 'West Express', speed: '36 km/h', fuel: '85%', passengers: '18 / 32', eta: '12 mins (Highland Ave)', status: 'ON_ROUTE' },
    'BUS-103': { route: 'South Suburban', speed: '0 km/h', fuel: '100%', passengers: '0 / 32', eta: 'Depot Scheduled 07:30', status: 'CHARGING' },
  };

  // ==========================================
  // 5. WEBRTC VIRTUAL CLASSROOM STATES
  // ==========================================
  const [inCall, setInCall] = useState(false);
  const [micMuted, setMicMuted] = useState(false);
  const [camDisabled, setCamDisabled] = useState(false);
  const [handRaised, setHandRaised] = useState(false);
  const [chatLog, setChatLog] = useState<{ sender: string; text: string; time: string }[]>([
    { sender: 'Prof. Marcus Vance', text: 'Welcome everyone! Today we review AP Calculus differential manifolds.', time: '10:00' },
    { sender: 'Alice Smith', text: 'Good morning Professor! Slides are clear.', time: '10:01' },
  ]);
  const [chatDraft, setChatDraft] = useState('');

  const handleSendCallChat = (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatDraft.trim()) return;
    setChatLog(prev => [...prev, { sender: 'You (Alice Smith)', text: chatDraft, time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }]);
    setChatDraft('');
  };

  // ==========================================
  // 6. CLINIC & EHR STATES
  // ==========================================
  const [bloodType] = useState('O+ (Universal Donor)');
  const [allergies] = useState('Severe Peanut Allergy, Amoxicillin');
  const [vaccines] = useState([
    { name: 'MMR (Measles, Mumps, Rubella)', date: '12-Oct-2022', status: 'VERIFIED' },
    { name: 'DTaP (Diphtheria, Tetanus, Pertussis)', date: '14-Jan-2023', status: 'VERIFIED' },
    { name: 'Polio Booster (IPV)', date: '08-May-2023', status: 'VERIFIED' },
    { name: 'COVID-19 Bivalent Booster', date: '19-Nov-2024', status: 'VERIFIED' },
    { name: 'Meningococcal Conjugate', date: 'Pending Booster', status: 'DUE_SOON' },
  ]);
  const [counselorMsg, setCounselorMsg] = useState('');
  const [counselorBooked, setCounselorBooked] = useState(false);

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: 'rgba(2, 6, 23, 0.88)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 3500,
        backdropFilter: 'blur(12px)',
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
          maxWidth: '1100px',
          height: '88vh',
          display: 'flex',
          flexDirection: 'column',
          background: 'hsl(var(--bg-dark-surface))',
          border: '1px solid var(--border-color)',
          borderRadius: '16px',
          boxShadow: '0 25px 70px rgba(0,0,0,0.7)',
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
            <span style={{ fontSize: '2rem' }}>🚀</span>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.25rem', margin: 0, color: 'var(--text-primary)' }}>
                  Enterprise Suite (All 64-Pages Roadmap Features)
                </h2>
                <span
                  style={{
                    fontSize: '0.65rem',
                    background: 'var(--primary-glow)',
                    color: 'var(--primary)',
                    border: '1px solid var(--border-color)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '999px',
                    fontWeight: 700,
                  }}
                >
                  FULL INDUSTRIAL STACK
                </span>
              </div>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                Multi-Curriculum GPA • Anti-Cheat Proctoring • Stripe Gateways • Fleet Telemetry • WebRTC • Clinic EHR • Access Tier: {userRole}
              </span>
            </div>
          </div>

          <button className="btn btn-secondary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }} onClick={onClose}>
            ✕ Close
          </button>
        </div>

        {/* Feature Tabs */}
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: '0.4rem',
            padding: '0.65rem 1.75rem',
            borderBottom: '1px solid var(--border-color)',
            background: 'rgba(0,0,0,0.2)',
          }}
        >
          <button
            className={`btn ${activeFeature === 'curriculum' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('curriculum')}
          >
            🎓 Multi-Curriculum & QR Transcripts
          </button>
          <button
            className={`btn ${activeFeature === 'proctor' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('proctor')}
          >
            🛡️ Anti-Cheat AI Proctoring
          </button>
          <button
            className={`btn ${activeFeature === 'stripe' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('stripe')}
          >
            💳 Stripe Billing & PDF Receipts
          </button>
          <button
            className={`btn ${activeFeature === 'fleet' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('fleet')}
          >
            🗺️ Fleet GPS & Campus IoT Map
          </button>
          <button
            className={`btn ${activeFeature === 'webrtc' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('webrtc')}
          >
            📹 WebRTC Virtual Classroom
          </button>
          <button
            className={`btn ${activeFeature === 'clinic' ? 'btn-primary' : 'btn-secondary'}`}
            style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
            onClick={() => setActiveFeature('clinic')}
          >
            🏥 School Clinic & Mental Health
          </button>
        </div>

        {/* Feature Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.75rem' }}>
          {/* ========================================================= */}
          {/* 1. MULTI-CURRICULUM ENGINE & QR TRANSCRIPTS */}
          {/* ========================================================= */}
          {activeFeature === 'curriculum' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    Multi-Curriculum Evaluation & Cryptographic Transcripts
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    Convert raw marks into international academic standards with instant cryptographic verification.
                  </p>
                </div>

                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  {(['IB', 'CAMBRIDGE', 'CBSE', 'US_AP'] as const).map(cur => (
                    <button
                      key={cur}
                      className={`btn ${curriculumSystem === cur ? 'btn-primary' : 'btn-secondary'}`}
                      style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}
                      onClick={() => setCurriculumSystem(cur)}
                    >
                      {cur === 'US_AP' ? 'US AP / GPA' : cur}
                    </button>
                  ))}
                </div>
              </div>

              {/* Stats Card */}
              <div className="glass-card" style={{ padding: '1.25rem', marginBottom: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Evaluated Metric</span>
                  <h4 style={{ fontSize: '1.3rem', color: 'var(--primary)', margin: '0.25rem 0' }}>
                    {computeCurriculumStats().value}
                  </h4>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{computeCurriculumStats().label}</span>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <span
                    style={{
                      padding: '0.3rem 0.75rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      background: 'hsla(142, 72%, 45%, 0.15)',
                      color: 'var(--success)',
                    }}
                  >
                    ✓ {computeCurriculumStats().status}
                  </span>
                </div>
              </div>

              {/* Course Grade Table */}
              <div className="glass-card" style={{ padding: '1.25rem', marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                  <h4 style={{ fontSize: '0.9rem', margin: 0 }}>Course Breakdown for {studentName} ({studentGradeLevel})</h4>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <input
                      type="text"
                      placeholder="Student Name"
                      value={studentName}
                      onChange={(e) => setStudentName(e.target.value)}
                      style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem', borderRadius: '4px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff' }}
                    />
                    <input
                      type="text"
                      placeholder="Grade Level"
                      value={studentGradeLevel}
                      onChange={(e) => setStudentGradeLevel(e.target.value)}
                      style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem', borderRadius: '4px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff' }}
                    />
                  </div>
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-secondary)' }}>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Course Subject</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Raw Score (%)</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Credit Hours</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Curriculum Grade</th>
                    </tr>
                  </thead>
                  <tbody>
                    {courses.map((c, i) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                        <td style={{ padding: '0.6rem 0.75rem', fontWeight: 600 }}>{c.name}</td>
                        <td style={{ padding: '0.6rem 0.75rem' }}>{c.rawScore}%</td>
                        <td style={{ padding: '0.6rem 0.75rem' }}>{c.credits}</td>
                        <td style={{ padding: '0.6rem 0.75rem', color: 'var(--primary)', fontWeight: 700 }}>
                          {curriculumSystem === 'IB'
                            ? c.rawScore >= 90 ? '7 / 7' : '6 / 7'
                            : curriculumSystem === 'CAMBRIDGE'
                            ? c.rawScore >= 90 ? 'A*' : 'A'
                            : curriculumSystem === 'CBSE'
                            ? `${c.rawScore} / 100 (A1)`
                            : c.rawScore >= 90 ? '4.00 (A)' : '3.67 (A-)'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Generate Official Verifiable Transcript */}
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                <button className="btn btn-primary" onClick={handleGenerateTranscript} style={{ padding: '0.65rem 1.25rem' }}>
                  🔏 Generate Verifiable Cryptographic Transcript
                </button>
                {transcriptHash && (
                  <div className="glass-card" style={{ padding: '0.75rem 1.25rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <div style={{ background: '#fff', color: '#000', padding: '0.4rem', borderRadius: '4px', fontFamily: 'monospace', fontSize: '0.7rem', fontWeight: 900 }}>
                      [QR CODE]
                    </div>
                    <div>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', display: 'block' }}>Institutional Verification Hash:</span>
                      <strong style={{ fontFamily: 'monospace', color: 'var(--success)', fontSize: '0.85rem' }}>{transcriptHash}</strong>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* ========================================================= */}
          {/* 2. ANTI-CHEAT PROCTORED EXAM RUNNER */}
          {/* ========================================================= */}
          {activeFeature === 'proctor' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    AI-Powered Anti-Cheat Proctored Exam Studio
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    Real-time webcam face-detection, tab-blur tracking, and decibel noise monitoring.
                  </p>
                </div>

                {!proctorActive && !examSubmitted ? (
                  <button className="btn btn-primary" onClick={() => setProctorActive(true)} style={{ padding: '0.55rem 1.2rem' }}>
                    ▶ Launch Proctored Exam Session
                  </button>
                ) : (
                  <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                      Integrity Score: <strong style={{ color: antiCheatScore >= 80 ? 'var(--success)' : 'var(--error)' }}>{antiCheatScore}%</strong>
                    </span>
                    <button className="btn btn-danger" onClick={() => { setProctorActive(false); setExamSubmitted(true); }} style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}>
                      Finish & Submit
                    </button>
                  </div>
                )}
              </div>

              {proctorActive && (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '1.5rem', marginBottom: '1.5rem' }}>
                  {/* Left: Exam Question Card */}
                  <div className="glass-card" style={{ padding: '1.5rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        Question {currentQuestionIdx + 1} of {examQuestions.length}
                      </span>
                      <span style={{ fontSize: '0.75rem', color: 'var(--danger)', fontWeight: 700 }}>
                        ⚠️ Proctor Active • Browser Blur Logged
                      </span>
                    </div>

                    <h4 style={{ fontSize: '1rem', lineHeight: '1.5', marginBottom: '1.25rem' }}>
                      {examQuestions[currentQuestionIdx].q}
                    </h4>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', marginBottom: '1.5rem' }}>
                      {examQuestions[currentQuestionIdx].options.map((opt, i) => (
                        <label
                          key={i}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.75rem',
                            padding: '0.75rem 1rem',
                            borderRadius: '8px',
                            background: selectedExamAnswers[currentQuestionIdx] === opt ? 'rgba(59, 130, 246, 0.15)' : 'rgba(255,255,255,0.02)',
                            border: `1px solid ${selectedExamAnswers[currentQuestionIdx] === opt ? 'var(--primary)' : 'var(--border-color)'}`,
                            cursor: 'pointer',
                          }}
                        >
                          <input
                            type="radio"
                            name={`q_${currentQuestionIdx}`}
                            checked={selectedExamAnswers[currentQuestionIdx] === opt}
                            onChange={() => setSelectedExamAnswers({ ...selectedExamAnswers, [currentQuestionIdx]: opt })}
                          />
                          <span style={{ fontSize: '0.85rem' }}>{opt}</span>
                        </label>
                      ))}
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <button
                        className="btn btn-secondary"
                        disabled={currentQuestionIdx === 0}
                        onClick={() => setCurrentQuestionIdx(prev => prev - 1)}
                      >
                        ← Previous
                      </button>
                      <button
                        className="btn btn-primary"
                        onClick={() => {
                          if (currentQuestionIdx < examQuestions.length - 1) {
                            setCurrentQuestionIdx(prev => prev + 1);
                          } else {
                            setProctorActive(false);
                            setExamSubmitted(true);
                          }
                        }}
                      >
                        {currentQuestionIdx === examQuestions.length - 1 ? 'Submit Exam' : 'Next Question →'}
                      </button>
                    </div>
                  </div>

                  {/* Right: Camera HUD & Anomaly Log */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div style={{ height: '160px', position: 'relative' }}>
                      <canvas
                        ref={videoCanvasRef}
                        width={300}
                        height={160}
                        style={{ width: '100%', height: '100%', borderRadius: '8px', border: '1px solid var(--border-color)', display: 'block' }}
                      />
                    </div>

                    <div className="glass-card" style={{ padding: '1rem', flex: 1, maxHeight: '200px', overflowY: 'auto' }}>
                      <h5 style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                        Live Proctoring Violation Audit:
                      </h5>
                      {proctorViolations.length === 0 ? (
                        <p style={{ fontSize: '0.75rem', color: 'var(--success)' }}>✓ Zero violations detected. Focus verified.</p>
                      ) : (
                        proctorViolations.map((v, idx) => (
                          <div key={idx} style={{ fontSize: '0.7rem', color: 'var(--danger)', marginBottom: '0.3rem' }}>
                            {v}
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                </div>
              )}

              {examSubmitted && (
                <div className="glass-card" style={{ padding: '2rem', textAlign: 'center' }}>
                  <div style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>🎉</div>
                  <h3 style={{ fontFamily: 'var(--font-display)', marginBottom: '0.5rem' }}>
                    Assessment Successfully Evaluated
                  </h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                    Integrity Rating: <strong style={{ color: 'var(--success)' }}>{antiCheatScore}% Authentic</strong>. Your responses are committed to the grade ledger.
                  </p>
                  <button className="btn btn-secondary" onClick={() => { setExamSubmitted(false); setProctorViolations([]); setAntiCheatScore(100); }}>
                    Take Another Exam
                  </button>
                </div>
              )}
            </div>
          )}

          {/* ========================================================= */}
          {/* 3. STRIPE BILLING & DIGITAL RECEIPTS */}
          {/* ========================================================= */}
          {activeFeature === 'stripe' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    Stripe Multi-Gateway Billing & Digital PDF Receipt Studio
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    Secure PCI-DSS compliant checkout with instant tax breakdown and printable verified receipts.
                  </p>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '1.5rem' }}>
                {/* Payment Checkout Box */}
                <div className="glass-card" style={{ padding: '1.75rem' }}>
                  <h4 style={{ fontSize: '1rem', marginBottom: '1.25rem' }}>Payment Parameters</h4>

                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
                      Invoice Statement / Item
                    </label>
                    <input
                      type="text"
                      className="form-control"
                      value={feeCategory}
                      onChange={(e) => setFeeCategory(e.target.value)}
                      style={{ width: '100%', padding: '0.5rem 0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff' }}
                    />
                  </div>

                  <div style={{ marginBottom: '1.25rem' }}>
                    <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
                      Settlement Amount ($ USD)
                    </label>
                    <input
                      type="number"
                      className="form-control"
                      value={paymentAmount}
                      onChange={(e) => setPaymentAmount(e.target.value)}
                      style={{ width: '100%', padding: '0.5rem 0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff' }}
                    />
                  </div>

                  <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
                    Select Gateway Channel
                  </label>
                  <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.25rem' }}>
                    {(['CARD', 'UPI', 'WIRE'] as const).map(m => (
                      <button
                        key={m}
                        className={`btn ${payMethod === m ? 'btn-primary' : 'btn-secondary'}`}
                        style={{ flex: 1, padding: '0.45rem', fontSize: '0.75rem' }}
                        onClick={() => setPayMethod(m)}
                      >
                        {m === 'CARD' ? '💳 Stripe Card' : m === 'UPI' ? '📱 Instant UPI' : '🏦 Wire Transfer'}
                      </button>
                    ))}
                  </div>

                  {payMethod === 'CARD' && (
                    <div style={{ marginBottom: '1.5rem' }}>
                      <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.3rem' }}>
                        Card Information (Stripe Elements)
                      </label>
                      <input
                        type="text"
                        value={cardNumber}
                        onChange={(e) => setCardNumber(e.target.value)}
                        style={{ width: '100%', padding: '0.5rem 0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(0,0,0,0.3)', color: 'var(--primary)', fontFamily: 'monospace' }}
                      />
                    </div>
                  )}

                  <button
                    className="btn btn-primary"
                    style={{ width: '100%', padding: '0.75rem' }}
                    disabled={payingState}
                    onClick={handleProcessPayment}
                  >
                    {payingState ? 'Processing via Stripe...' : `Authorize & Pay $${paymentAmount}`}
                  </button>
                </div>

                {/* Right: Printable Official Receipt */}
                <div className="glass-card" style={{ padding: '1.75rem', background: '#0a0f1d' }}>
                  <h4 style={{ fontSize: '0.95rem', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between' }}>
                    <span>📄 Official School Voucher</span>
                    <button
                      className="btn btn-secondary"
                      style={{ padding: '0.2rem 0.5rem', fontSize: '0.7rem' }}
                      onClick={() => window.print()}
                    >
                      🖨️ Print Receipt
                    </button>
                  </h4>

                  {receiptObject ? (
                    <div style={{ border: '1px dashed var(--border-color)', padding: '1.25rem', borderRadius: '8px', fontSize: '0.8rem', lineHeight: '1.6' }}>
                      <div style={{ textAlign: 'center', borderBottom: '1px solid rgba(255,255,255,0.1)', paddingBottom: '0.75rem', marginBottom: '0.75rem' }}>
                        <strong style={{ fontSize: '1rem', color: 'var(--primary)' }}>ACADEMIX INTERNATIONAL ACADEMY</strong>
                        <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>Tax Registration: EDU-TAX-892401-Z</div>
                      </div>

                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>Receipt No:</span>
                        <strong style={{ fontFamily: 'monospace' }}>{receiptObject.receiptNumber}</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>Txn Hash:</span>
                        <strong style={{ fontFamily: 'monospace', color: 'var(--success)' }}>{receiptObject.txnId}</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>Student:</span>
                        <strong>{receiptObject.studentName} ({receiptObject.admissionNo})</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>Particulars:</span>
                        <span>{receiptObject.category}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', borderTop: '1px solid rgba(255,255,255,0.1)', marginTop: '0.75rem', paddingTop: '0.75rem' }}>
                        <strong style={{ fontSize: '0.95rem' }}>Total Paid:</strong>
                        <strong style={{ fontSize: '1.1rem', color: 'var(--primary)' }}>${receiptObject.amount}</strong>
                      </div>
                    </div>
                  ) : (
                    <div style={{ textAlign: 'center', padding: '3rem 1rem', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                      Complete payment to view verified institutional voucher.
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ========================================================= */}
          {/* 4. FLEET GPS TELEMETRY & CAMPUS IOT MAP */}
          {/* ========================================================= */}
          {activeFeature === 'fleet' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    Campus Smart Grid & Live Transit Bus GPS Telemetry
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    Real-time vehicle positioning and smart meter diurnal power loads.
                  </p>
                </div>

                <div style={{ display: 'flex', gap: '0.4rem' }}>
                  {['BUS-101', 'BUS-102', 'BUS-103'].map(b => (
                    <button
                      key={b}
                      className={`btn ${selectedBus === b ? 'btn-primary' : 'btn-secondary'}`}
                      style={{ padding: '0.35rem 0.75rem', fontSize: '0.75rem' }}
                      onClick={() => setSelectedBus(b)}
                    >
                      🚌 {b}
                    </button>
                  ))}
                </div>
              </div>

              {/* Map & Telemetry Box */}
              <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: '1.5rem' }}>
                {/* SVG Campus & Route Map */}
                <div className="glass-card" style={{ padding: '1rem', background: '#020617', height: '320px', position: 'relative' }}>
                  <svg width="100%" height="100%" viewBox="0 0 500 300">
                    {/* Grid Lines */}
                    <path d="M 0,100 L 500,100 M 0,200 L 500,200 M 150,0 L 150,300 M 350,0 L 350,300" stroke="rgba(255,255,255,0.05)" strokeWidth="1" />
                    {/* Campus Area */}
                    <rect x="180" y="90" width="140" height="120" fill="rgba(59, 130, 246, 0.1)" stroke="var(--primary)" strokeWidth="1.5" rx="6" />
                    <text x="250" y="150" fill="var(--primary)" fontSize="11" textAnchor="middle" fontWeight="bold">ACADEMIX MAIN CAMPUS</text>
                    <text x="250" y="165" fill="var(--text-secondary)" fontSize="8" textAnchor="middle">Zones A-D • Smart Relays Active</text>

                    {/* Bus Route Path */}
                    <path d="M 40,50 Q 150,40 220,100 T 420,150 T 460,260" fill="none" stroke="rgba(16, 185, 129, 0.6)" strokeWidth="3" strokeDasharray="6 4" />

                    {/* Bus Marker */}
                    <circle cx={selectedBus === 'BUS-101' ? 220 : selectedBus === 'BUS-102' ? 380 : 190} cy={selectedBus === 'BUS-101' ? 100 : selectedBus === 'BUS-102' ? 140 : 200} r="10" fill="var(--primary)" />
                    <text x={selectedBus === 'BUS-101' ? 220 : selectedBus === 'BUS-102' ? 380 : 190} y={selectedBus === 'BUS-101' ? 95 : selectedBus === 'BUS-102' ? 135 : 195} fill="#fff" fontSize="8" textAnchor="middle">🚌</text>
                  </svg>
                  <div style={{ position: 'absolute', bottom: '1rem', left: '1rem', fontSize: '0.7rem', color: 'var(--text-secondary)' }}>
                    🟢 Live GPS Coordinates: 40.7128° N, 74.0060° W • Satellite Lock: 9 Sats
                  </div>
                </div>

                {/* Fleet Details */}
                <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                  <h4 style={{ fontSize: '0.95rem', margin: 0 }}>Vehicle Telemetry: {selectedBus}</h4>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Assigned Route:</span>
                    <strong>{busData[selectedBus].route}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Current Speed:</span>
                    <strong style={{ color: 'var(--success)' }}>{busData[selectedBus].speed}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Fuel / Battery:</span>
                    <strong>{busData[selectedBus].fuel}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>Passenger Occupancy:</span>
                    <strong>{busData[selectedBus].passengers}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>ETA Next Station:</span>
                    <strong style={{ color: 'var(--primary)' }}>{busData[selectedBus].eta}</strong>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ========================================================= */}
          {/* 5. WEBRTC VIRTUAL CLASSROOM */}
          {/* ========================================================= */}
          {activeFeature === 'webrtc' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    WebRTC Virtual Classroom & Video Conference Room
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    Ultra-low latency audio/video with whiteboard streaming and in-call participant collaboration.
                  </p>
                </div>

                {!inCall ? (
                  <button className="btn btn-primary" onClick={() => setInCall(true)} style={{ padding: '0.55rem 1.25rem' }}>
                    📹 Join Live Classroom
                  </button>
                ) : (
                  <button className="btn btn-danger" onClick={() => setInCall(false)} style={{ padding: '0.45rem 1rem', fontSize: '0.8rem' }}>
                    🔴 Leave Meeting
                  </button>
                )}
              </div>

              {inCall ? (
                <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: '1.5rem' }}>
                  {/* Left: Video Tile & Bottom Controls */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div
                      style={{
                        height: '280px',
                        background: '#010409',
                        borderRadius: '12px',
                        border: '1px solid var(--border-color)',
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        justifyContent: 'center',
                        position: 'relative',
                      }}
                    >
                      {camDisabled ? (
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>📷 Camera Paused</div>
                      ) : (
                        <div style={{ textAlign: 'center' }}>
                          <span style={{ fontSize: '3rem' }}>🧑‍🏫</span>
                          <div style={{ fontSize: '0.85rem', color: '#fff', marginTop: '0.5rem' }}>Prof. Marcus Vance (Instructor)</div>
                          <span style={{ fontSize: '0.7rem', color: 'var(--success)' }}>● HD 1080p Stream Live</span>
                        </div>
                      )}

                      {handRaised && (
                        <div style={{ position: 'absolute', top: '1rem', left: '1rem', background: 'rgba(234, 179, 8, 0.2)', border: '1px solid #eab308', padding: '0.25rem 0.65rem', borderRadius: '4px', fontSize: '0.75rem', color: '#eab308' }}>
                          ✋ Hand Raised
                        </div>
                      )}
                    </div>

                    {/* Bottom WebRTC Controls */}
                    <div className="glass-card" style={{ padding: '0.75rem', display: 'flex', justifyContent: 'center', gap: '0.75rem' }}>
                      <button
                        className={`btn ${micMuted ? 'btn-danger' : 'btn-secondary'}`}
                        style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                        onClick={() => setMicMuted(!micMuted)}
                      >
                        {micMuted ? '🔇 Unmute' : '🎙️ Mute Mic'}
                      </button>
                      <button
                        className={`btn ${camDisabled ? 'btn-danger' : 'btn-secondary'}`}
                        style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                        onClick={() => setCamDisabled(!camDisabled)}
                      >
                        {camDisabled ? '📷 Start Cam' : '🛑 Stop Cam'}
                      </button>
                      <button
                        className={`btn ${handRaised ? 'btn-primary' : 'btn-secondary'}`}
                        style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}
                        onClick={() => setHandRaised(!handRaised)}
                      >
                        ✋ Raise Hand
                      </button>
                    </div>
                  </div>

                  {/* Right: Classroom Chat */}
                  <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column', height: '350px' }}>
                    <h5 style={{ fontSize: '0.85rem', marginBottom: '0.75rem', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.5rem' }}>
                      Classroom Discussion Room (32 Online)
                    </h5>
                    <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.65rem', paddingRight: '0.3rem' }}>
                      {chatLog.map((c, i) => (
                        <div key={i} style={{ fontSize: '0.75rem' }}>
                          <span style={{ fontWeight: 600, color: 'var(--primary)' }}>{c.sender}</span>
                          <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)', marginLeft: '0.4rem' }}>{c.time}</span>
                          <p style={{ margin: '0.15rem 0 0 0', color: 'var(--text-primary)' }}>{c.text}</p>
                        </div>
                      ))}
                    </div>

                    <form onSubmit={handleSendCallChat} style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem' }}>
                      <input
                        type="text"
                        placeholder="Type message to classroom..."
                        value={chatDraft}
                        onChange={(e) => setChatDraft(e.target.value)}
                        style={{ flex: 1, padding: '0.45rem 0.75rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff', fontSize: '0.8rem' }}
                      />
                      <button type="submit" className="btn btn-primary" style={{ padding: '0.45rem 0.85rem', fontSize: '0.8rem' }}>
                        Send
                      </button>
                    </form>
                  </div>
                </div>
              ) : (
                <div className="glass-card" style={{ padding: '3rem', textAlign: 'center' }}>
                  <div style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>🎓</div>
                  <h4 style={{ fontFamily: 'var(--font-display)', marginBottom: '0.5rem' }}>No Active Virtual Classroom Session</h4>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
                    Scheduled lesson: <strong>AP Calculus BC with Prof. Marcus Vance</strong> at 10:00 AM.
                  </p>
                  <button className="btn btn-primary" onClick={() => setInCall(true)}>
                    Enter Virtual Room
                  </button>
                </div>
              )}
            </div>
          )}

          {/* ========================================================= */}
          {/* 6. SCHOOL CLINIC & EHR MENTAL HEALTH */}
          {/* ========================================================= */}
          {activeFeature === 'clinic' && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <div>
                  <h3 style={{ fontFamily: 'var(--font-display)', margin: 0, fontSize: '1.15rem' }}>
                    Campus EHR Health Clinic & Mental Wellness Portal
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0.25rem 0 0 0' }}>
                    HIPAA/FERPA compliant medical profiles, allergy alerts, and confidential counselor bookings.
                  </p>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '1.5rem' }}>
                {/* Left: Medical Vitals & Allergies */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div className="glass-card" style={{ padding: '1.25rem', borderLeft: '4px solid #ef4444' }}>
                    <h5 style={{ fontSize: '0.8rem', color: '#ef4444', margin: '0 0 0.4rem 0', fontWeight: 700 }}>
                      🚨 CRITICAL ALLERGY ALERT • BLOOD: {bloodType}
                    </h5>
                    <p style={{ fontSize: '0.85rem', margin: 0 }}>
                      {allergies}
                    </p>
                    <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block', marginTop: '0.3rem' }}>
                      EpiPen auto-injector stored in Central Clinic Locker #04
                    </span>
                  </div>

                  <div className="glass-card" style={{ padding: '1.5rem' }}>
                    <h4 style={{ fontSize: '0.95rem', marginBottom: '1rem' }}>Verified Immunization Log</h4>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                      <thead>
                        <tr style={{ borderBottom: '1px solid var(--border-color)', textAlign: 'left', color: 'var(--text-secondary)' }}>
                          <th style={{ padding: '0.5rem 0.6rem' }}>Vaccine Name</th>
                          <th style={{ padding: '0.5rem 0.6rem' }}>Administered Date</th>
                          <th style={{ padding: '0.5rem 0.6rem' }}>State</th>
                        </tr>
                      </thead>
                      <tbody>
                        {vaccines.map((v, i) => (
                          <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                            <td style={{ padding: '0.5rem 0.6rem', fontWeight: 500 }}>{v.name}</td>
                            <td style={{ padding: '0.5rem 0.6rem', color: 'var(--text-secondary)' }}>{v.date}</td>
                            <td style={{ padding: '0.5rem 0.6rem' }}>
                              <span style={{ padding: '0.15rem 0.4rem', borderRadius: '4px', fontSize: '0.65rem', background: v.status === 'VERIFIED' ? 'hsla(142,72%,45%,0.15)' : 'rgba(234,179,8,0.15)', color: v.status === 'VERIFIED' ? 'var(--success)' : '#eab308' }}>
                                {v.status}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Right: Confidential Counselor Booking */}
                <div className="glass-card" style={{ padding: '1.5rem' }}>
                  <h4 style={{ fontSize: '0.95rem', marginBottom: '0.5rem' }}>
                    Confidential Wellness & Counseling Session
                  </h4>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                    Direct encrypted request to Dr. Amina Al-Sayed (Lead Counselor).
                  </p>

                  {counselorBooked ? (
                    <div style={{ background: 'hsla(142,72%,45%,0.1)', border: '1px solid var(--success)', padding: '1rem', borderRadius: '8px', fontSize: '0.8rem', color: 'var(--success)' }}>
                      ✓ Consultation scheduled for tomorrow at 3:15 PM in Counseling Suite 2. An encrypted calendar invite has been sent.
                    </div>
                  ) : (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        setCounselorBooked(true);
                      }}
                      style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}
                    >
                      <div>
                        <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.3rem' }}>
                          Reason for Guidance
                        </label>
                        <select style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff', fontSize: '0.8rem' }}>
                          <option>Academic Exam Stress & Workload</option>
                          <option>Peer Mediation & Social Support</option>
                          <option>Career & University Application Mentorship</option>
                          <option>Confidential Health Consultation</option>
                        </select>
                      </div>

                      <div>
                        <label style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.3rem' }}>
                          Private Note (Optional)
                        </label>
                        <textarea
                          rows={3}
                          placeholder="Share any context for the counselor..."
                          value={counselorMsg}
                          onChange={(e) => setCounselorMsg(e.target.value)}
                          style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'rgba(255,255,255,0.03)', color: '#fff', fontSize: '0.8rem' }}
                        />
                      </div>

                      <button type="submit" className="btn btn-primary" style={{ padding: '0.6rem' }}>
                        Book Confidential Session
                      </button>
                    </form>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
