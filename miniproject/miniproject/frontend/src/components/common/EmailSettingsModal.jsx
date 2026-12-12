import React, { useState, useEffect } from 'react';
import { 
  Mail, 
  CheckCircle2, 
  AlertTriangle, 
  Send, 
  ShieldCheck, 
  Clock, 
  Bell, 
  Server, 
  RefreshCw, 
  X, 
  Loader2,
  Check,
  Calendar,
  Layers,
  ArrowRight
} from 'lucide-react';
import { emailSettingsApi } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export const EmailSettingsModal = ({ isOpen, onClose }) => {
  const { user, activeRole } = useAuth();
  const [activeTab, setActiveTab] = useState('preferences');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [requestingCode, setRequestingCode] = useState(false);
  const [verifyingCode, setVerifyingCode] = useState(false);

  // Form State
  const [email, setEmail] = useState('');
  const [isVerified, setIsVerified] = useState(false);
  const [notifyTimetable, setNotifyTimetable] = useState(true);
  const [notifyLeave, setNotifyLeave] = useState(true);
  const [notifySubstitutions, setNotifySubstitutions] = useState(true);
  const [notifyAnnouncements, setNotifyAnnouncements] = useState(true);
  const [notifyConflicts, setNotifyConflicts] = useState(true);

  // Verification state
  const [showCodeInput, setShowCodeInput] = useState(false);
  const [verificationCode, setVerificationCode] = useState('');
  const [fallbackCode, setFallbackCode] = useState('');
  const [verificationMsg, setVerificationMsg] = useState(null);
  const [saveSuccessMsg, setSaveSuccessMsg] = useState('');

  // History & System Diagnostics
  const [notificationLogs, setNotificationLogs] = useState([]);
  const [systemStatus, setSystemStatus] = useState(null);
  const [testingSend, setTestingSend] = useState(false);
  const [testResult, setTestResult] = useState(null);

  useEffect(() => {
    if (isOpen) {
      loadSettings();
    }
  }, [isOpen]);

  const loadSettings = async () => {
    try {
      setLoading(true);
      const res = await emailSettingsApi.getSettings();
      const data = res.data;
      setEmail(data.email || '');
      setIsVerified(data.is_verified || false);
      setNotifyTimetable(data.notify_timetable_changes ?? true);
      setNotifyLeave(data.notify_leave_updates ?? true);
      setNotifySubstitutions(data.notify_substitutions ?? true);
      setNotifyAnnouncements(data.notify_announcements ?? true);
      setNotifyConflicts(data.notify_conflict_alerts ?? true);

      // Fetch user's notification audit logs
      const logsRes = await emailSettingsApi.getNotifications();
      setNotificationLogs(logsRes.data || []);

      // If admin, load SMTP system status
      if (activeRole === 'admin') {
        try {
          const sysRes = await emailSettingsApi.getSystemStatus();
          setSystemStatus(sysRes.data);
        } catch (sysErr) {
          console.warn("Could not load SMTP diagnostics:", sysErr);
        }
      }
    } catch (err) {
      console.error("Failed to load email settings:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSavePreferences = async (e) => {
    e?.preventDefault();
    try {
      setSaving(true);
      setSaveSuccessMsg('');
      const payload = {
        email: email.trim(),
        notify_timetable_changes: notifyTimetable,
        notify_leave_updates: notifyLeave,
        notify_substitutions: notifySubstitutions,
        notify_announcements: notifyAnnouncements,
        notify_conflict_alerts: notifyConflicts
      };
      const res = await emailSettingsApi.updateSettings(payload);
      setIsVerified(res.data.is_verified);
      setSaveSuccessMsg('Notification preferences saved successfully!');
      setTimeout(() => setSaveSuccessMsg(''), 3000);
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to update email preferences");
    } finally {
      setSaving(false);
    }
  };

  const handleRequestVerification = async () => {
    if (!email.trim() || !email.includes('@')) {
      alert("Please enter a valid email address first.");
      return;
    }
    try {
      setRequestingCode(true);
      setVerificationMsg(null);
      const res = await emailSettingsApi.requestVerification({ email: email.trim() });
      setShowCodeInput(true);
      setVerificationMsg({
        type: 'success',
        text: `Verification code sent to ${email.trim()}! Valid for 15 minutes.`
      });
    } catch (err) {
      setVerificationMsg({
        type: 'error',
        text: err.response?.data?.detail || "Failed to send verification email"
      });
    } finally {
      setRequestingCode(false);
    }
  };

  const handleVerifyCode = async () => {
    if (!verificationCode.trim()) {
      alert("Please enter the 6-digit verification code.");
      return;
    }
    try {
      setVerifyingCode(true);
      setVerificationMsg(null);
      const res = await emailSettingsApi.verifyCode({ code: verificationCode.trim() });
      setIsVerified(true);
      setShowCodeInput(false);
      setVerificationCode('');
      setVerificationMsg({
        type: 'success',
        text: `Email address verified successfully! Automated notifications are now live.`
      });
      loadSettings();
    } catch (err) {
      setVerificationMsg({
        type: 'error',
        text: err.response?.data?.detail || "Invalid or expired verification code."
      });
    } finally {
      setVerifyingCode(false);
    }
  };

  const handleSendTestEmail = async () => {
    setTestingSend(true);
    setTestResult(null);
    try {
      const res = await emailSettingsApi.testSend();
      setTestResult({
        success: res.data.success,
        message: res.data.message || (res.data.success ? `Delivered test notification to ${email}!` : res.data.error)
      });
      loadSettings();
    } catch (err) {
      setTestResult({
        success: false,
        message: err.response?.data?.detail || "Could not dispatch test email. Please check your Google App Password in .env."
      });
    } finally {
      setTestingSend(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm animate-fade-in">
      <div className="bg-[#0b1424] border border-slate-800 text-slate-200 rounded-2xl w-full max-w-2xl max-h-[90vh] shadow-2xl flex flex-col overflow-hidden">
        
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between bg-[#070e1a]">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600/20 border border-blue-500/30 flex items-center justify-center text-blue-400">
              <Mail className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-white">Email Settings & Notification Preferences</h2>
              <p className="text-xs text-slate-400">Manage your verified recipient address and subscription alerts</p>
            </div>
          </div>
          <button 
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/60 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tab Selection */}
        <div className="flex border-b border-slate-800/80 px-6 bg-[#091120] text-xs">
          <button
            onClick={() => setActiveTab('preferences')}
            className={`py-3 px-4 font-medium border-b-2 transition-all flex items-center gap-2 ${
              activeTab === 'preferences'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Bell className="w-3.5 h-3.5" />
            Preferences & Verification
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`py-3 px-4 font-medium border-b-2 transition-all flex items-center gap-2 ${
              activeTab === 'history'
                ? 'border-blue-500 text-blue-400 font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            Recent Notifications ({notificationLogs.length})
          </button>
          {activeRole === 'admin' && (
            <button
              onClick={() => setActiveTab('system')}
              className={`py-3 px-4 font-medium border-b-2 transition-all flex items-center gap-2 ${
                activeTab === 'system'
                  ? 'border-blue-500 text-blue-400 font-semibold'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Server className="w-3.5 h-3.5" />
              SMTP System Status
            </button>
          )}
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {loading ? (
            <div className="py-12 flex flex-col items-center justify-center gap-3 text-slate-400 text-sm">
              <Loader2 className="w-7 h-7 text-blue-500 animate-spin" />
              <span>Loading email configurations...</span>
            </div>
          ) : activeTab === 'preferences' ? (
            <div className="space-y-6">
              
              {/* Feedback Toasts */}
              {saveSuccessMsg && (
                <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs flex items-center gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                  <span>{saveSuccessMsg}</span>
                </div>
              )}
              {verificationMsg && (
                <div className={`p-3.5 rounded-xl text-xs flex items-center gap-2.5 ${
                  verificationMsg.type === 'success'
                    ? 'bg-blue-500/10 border border-blue-500/30 text-blue-300'
                    : 'bg-rose-500/10 border border-rose-500/30 text-rose-300'
                }`}>
                  {verificationMsg.type === 'success' ? (
                    <CheckCircle2 className="w-4 h-4 text-blue-400 flex-shrink-0" />
                  ) : (
                    <AlertTriangle className="w-4 h-4 text-rose-400 flex-shrink-0" />
                  )}
                  <span>{verificationMsg.text}</span>
                </div>
              )}

              {/* Email Address Section */}
              <div className="bg-[#0e192c] border border-slate-800/80 rounded-xl p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-semibold text-slate-300 flex items-center gap-2">
                    <span>Recipient Email Address</span>
                    {isVerified ? (
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                        <Check className="w-3 h-3" /> Verified
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30 flex items-center gap-1">
                        <AlertTriangle className="w-3 h-3" /> Unverified
                      </span>
                    )}
                  </label>
                  {!isVerified && (
                    <button
                      type="button"
                      onClick={handleRequestVerification}
                      disabled={requestingCode}
                      className="text-xs text-blue-400 hover:text-blue-300 font-medium underline flex items-center gap-1 disabled:opacity-50"
                    >
                      {requestingCode && <Loader2 className="w-3 h-3 animate-spin" />}
                      Request Verification Code
                    </button>
                  )}
                </div>

                <div className="flex gap-2">
                  <div className="relative flex-1">
                    <Mail className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => {
                        setEmail(e.target.value);
                        if (isVerified) setIsVerified(false);
                      }}
                      placeholder="e.g. yourname@gmail.com"
                      className="w-full bg-[#08101c] border border-slate-700/80 rounded-lg pl-9 pr-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 font-mono"
                    />
                  </div>
                  <button
                    type="button"
                    onClick={handleSavePreferences}
                    disabled={saving}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
                  >
                    {saving ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Check className="w-3.5 h-3.5" />}
                    Save
                  </button>
                </div>
                <p className="text-[11px] text-slate-400">
                  Notifications are dispatched only to verified addresses. If you alter your email address, a new verification code will be required.
                </p>

                {/* 6-Digit Code Verification Box */}
                {showCodeInput && !isVerified && (
                  <div className="mt-3 p-3.5 rounded-lg bg-blue-950/40 border border-blue-500/30 space-y-2.5 animate-slide-down">
                    <p className="text-xs text-blue-200 font-medium">
                      Enter the 6-digit verification code sent to your email:
                    </p>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        maxLength="6"
                        value={verificationCode}
                        onChange={(e) => setVerificationCode(e.target.value)}
                        placeholder="123456"
                        className="w-36 bg-[#08101c] border border-blue-500/40 rounded-lg px-3 py-1.5 text-sm font-mono text-center tracking-widest text-white focus:outline-none focus:border-blue-400"
                      />
                      <button
                        type="button"
                        onClick={handleVerifyCode}
                        disabled={verifyingCode}
                        className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold transition-colors disabled:opacity-50 flex items-center gap-1"
                      >
                        {verifyingCode ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ShieldCheck className="w-3.5 h-3.5" />}
                        Confirm Code
                      </button>
                    </div>
                  </div>
                )}

                {/* Test Dispatch Button for Verified Users */}
                {isVerified && (
                  <div className="pt-3 border-t border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5">
                    <p className="text-[11px] text-slate-400">
                      Verify live Gmail delivery to <strong className="text-slate-200">{email}</strong>
                    </p>
                    <button
                      type="button"
                      onClick={handleSendTestEmail}
                      disabled={testingSend}
                      className="px-3 py-1.5 rounded-lg bg-blue-600/90 hover:bg-blue-600 text-white text-xs font-bold transition-all flex items-center justify-center gap-1.5 shadow-sm shadow-blue-500/20 disabled:opacity-50"
                    >
                      {testingSend ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
                      <span>Send Test Email</span>
                    </button>
                  </div>
                )}

                {testResult && (
                  <div className={`p-3 rounded-xl text-xs flex items-center gap-2.5 mt-2 ${
                    testResult.success
                      ? 'bg-emerald-500/10 border border-emerald-500/30 text-emerald-300'
                      : 'bg-rose-500/10 border border-rose-500/30 text-rose-300'
                  }`}>
                    {testResult.success ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                    ) : (
                      <AlertTriangle className="w-4 h-4 text-rose-400 flex-shrink-0" />
                    )}
                    <span className="leading-relaxed">{testResult.message}</span>
                  </div>
                )}
              </div>

              {/* Notification Categories / Toggles */}
              <div className="bg-[#0e192c] border border-slate-800/80 rounded-xl p-4 space-y-3.5">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Notification Subscriptions
                </h3>

                <div className="space-y-3 text-xs">
                  <label className="flex items-center justify-between p-2.5 rounded-lg bg-[#08101c]/60 hover:bg-[#08101c] transition-colors cursor-pointer">
                    <div className="space-y-0.5">
                      <p className="font-semibold text-slate-200">📅 Timetable Schedule Changes</p>
                      <p className="text-[11px] text-slate-400">Receive alerts whenever your classes, periods, or rooms are altered</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifyTimetable}
                      onChange={(e) => setNotifyTimetable(e.target.checked)}
                      className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 bg-slate-800 border-slate-700"
                    />
                  </label>

                  <label className="flex items-center justify-between p-2.5 rounded-lg bg-[#08101c]/60 hover:bg-[#08101c] transition-colors cursor-pointer">
                    <div className="space-y-0.5">
                      <p className="font-semibold text-slate-200">🔄 Faculty Substitutions & Duty Assignments</p>
                      <p className="text-[11px] text-slate-400">Receive notices for substitute coverage or replacement assignments</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifySubstitutions}
                      onChange={(e) => setNotifySubstitutions(e.target.checked)}
                      className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 bg-slate-800 border-slate-700"
                    />
                  </label>

                  <label className="flex items-center justify-between p-2.5 rounded-lg bg-[#08101c]/60 hover:bg-[#08101c] transition-colors cursor-pointer">
                    <div className="space-y-0.5">
                      <p className="font-semibold text-slate-200">📋 Leave Request Updates</p>
                      <p className="text-[11px] text-slate-400">Receive updates when leave applications are submitted, approved, or resolved</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifyLeave}
                      onChange={(e) => setNotifyLeave(e.target.checked)}
                      className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 bg-slate-800 border-slate-700"
                    />
                  </label>

                  <label className="flex items-center justify-between p-2.5 rounded-lg bg-[#08101c]/60 hover:bg-[#08101c] transition-colors cursor-pointer">
                    <div className="space-y-0.5">
                      <p className="font-semibold text-slate-200">📢 Academic & Institution Announcements</p>
                      <p className="text-[11px] text-slate-400">Important dates, semester schedules, and general academic notices</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifyAnnouncements}
                      onChange={(e) => setNotifyAnnouncements(e.target.checked)}
                      className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 bg-slate-800 border-slate-700"
                    />
                  </label>

                  {activeRole === 'admin' && (
                    <label className="flex items-center justify-between p-2.5 rounded-lg bg-[#08101c]/60 hover:bg-[#08101c] transition-colors cursor-pointer">
                      <div className="space-y-0.5">
                        <p className="font-semibold text-amber-300">⚠️ Scheduling Conflicts & System Alerts</p>
                        <p className="text-[11px] text-slate-400">Alerts for CP-SAT hard conflicts and solver optimization milestones</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={notifyConflicts}
                        onChange={(e) => setNotifyConflicts(e.target.checked)}
                        className="w-4 h-4 rounded text-amber-500 focus:ring-amber-500 bg-slate-800 border-slate-700"
                      />
                    </label>
                  )}
                </div>
              </div>
            </div>
          ) : activeTab === 'history' ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Recent Email Delivery Audit Log
                </h3>
                <button
                  onClick={loadSettings}
                  className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1"
                >
                  <RefreshCw className="w-3 h-3" /> Refresh
                </button>
              </div>

              {notificationLogs.length === 0 ? (
                <div className="py-8 text-center text-slate-500 text-xs">
                  No automated notification logs recorded for this account yet.
                </div>
              ) : (
                <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
                  {notificationLogs.map((log) => (
                    <div 
                      key={log.id} 
                      className="p-3 rounded-xl bg-[#0e192c] border border-slate-800 text-xs space-y-1 hover:border-slate-700 transition-colors"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-white truncate max-w-[340px]">
                          {log.subject}
                        </span>
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          log.status === 'SENT'
                            ? 'bg-emerald-500/20 text-emerald-400'
                            : log.status === 'SIMULATED'
                            ? 'bg-blue-500/20 text-blue-300'
                            : 'bg-rose-500/20 text-rose-400'
                        }`}>
                          {log.status}
                        </span>
                      </div>
                      <div className="flex items-center justify-between text-[11px] text-slate-400">
                        <span>Event: <strong className="text-slate-300 font-mono">{log.event_type}</strong></span>
                        <span>{new Date(log.created_at).toLocaleString()}</span>
                      </div>
                      {log.error_message && (
                        <p className="text-[10px] text-amber-400/90 font-mono truncate">
                          Info: {log.error_message}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            /* Admin SMTP System Status Tab */
            <div className="space-y-4">
              <div className="bg-[#0e192c] border border-slate-800/80 rounded-xl p-4 space-y-3">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                  <Server className="w-4 h-4 text-blue-400" />
                  SMTP Service Configuration
                </h3>

                {systemStatus ? (
                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div className="p-3 rounded-lg bg-[#08101c] space-y-1">
                      <p className="text-slate-400">Current Mode</p>
                      <p className="font-bold text-emerald-400">{systemStatus.mode}</p>
                    </div>
                    <div className="p-3 rounded-lg bg-[#08101c] space-y-1">
                      <p className="text-slate-400">SMTP Host</p>
                      <p className="font-mono text-white truncate">{systemStatus.host}</p>
                    </div>
                    <div className="p-3 rounded-lg bg-[#08101c] space-y-1">
                      <p className="text-slate-400">Sender Address</p>
                      <p className="font-mono text-white truncate">{systemStatus.from_email}</p>
                    </div>
                    <div className="p-3 rounded-lg bg-[#08101c] space-y-1">
                      <p className="text-slate-400">Port / Security</p>
                      <p className="font-mono text-white">
                        {systemStatus.port || 587} (TLS: {systemStatus.use_tls ? 'Yes' : 'No'})
                      </p>
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-400">System diagnostics unavailable.</p>
                )}
              </div>

              {systemStatus && (
                <div className="grid grid-cols-3 gap-3 text-center text-xs">
                  <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
                    <p className="text-xl font-bold">{systemStatus.total_sent}</p>
                    <p className="text-[11px] text-slate-400">Live Dispatched</p>
                  </div>
                  <div className="p-3 rounded-xl bg-blue-500/10 border border-blue-500/20 text-blue-400">
                    <p className="text-xl font-bold">{systemStatus.total_simulated}</p>
                    <p className="text-[11px] text-slate-400">Simulated (Dev)</p>
                  </div>
                  <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400">
                    <p className="text-xl font-bold">{systemStatus.total_failed}</p>
                    <p className="text-[11px] text-slate-400">Failed / Retried</p>
                  </div>
                </div>
              )}

              <div className="p-3.5 rounded-xl bg-slate-900 border border-slate-800 text-[11px] text-slate-400 space-y-1.5 leading-relaxed">
                <p className="font-semibold text-slate-200">How to configure Live Gmail SMTP:</p>
                <ol className="list-decimal pl-4 space-y-1">
                  <li>In Google Account Security, enable 2-Step Verification.</li>
                  <li>Create an <strong>App Password</strong> (16 characters).</li>
                  <li>In <code>backend/.env</code>, configure: <code>SMTP_HOST=smtp.gmail.com</code>, <code>SMTP_PORT=587</code>, <code>SMTP_USER=your_email@gmail.com</code>, <code>SMTP_PASSWORD=your_app_password</code>.</li>
                  <li>Restart backend: Emails will now dispatch through live Gmail SMTP!</li>
                </ol>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3.5 border-t border-slate-800/80 bg-[#070e1a] flex items-center justify-between">
          <p className="text-[11px] text-slate-500 font-mono">
            NEP 2020 Notification Engine • SIH25091
          </p>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition-colors"
          >
            Close
          </button>
        </div>

      </div>
    </div>
  );
};
