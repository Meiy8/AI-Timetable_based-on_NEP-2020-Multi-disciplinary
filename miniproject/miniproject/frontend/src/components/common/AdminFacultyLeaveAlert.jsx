import React, { useState, useEffect } from 'react';
import { 
  AlertTriangle, 
  Sparkles, 
  CheckCircle2, 
  UserCheck, 
  Calendar, 
  Clock, 
  Eye, 
  RefreshCw, 
  Users, 
  ArrowRight,
  ShieldAlert,
  Loader2,
  XCircle
} from 'lucide-react';
import { facultyLeavesApi, academicApi } from '../../services/api';
import { Modal } from './Modal';

export const AdminFacultyLeaveAlert = ({ onActionCompleted }) => {
  const [pendingLeaves, setPendingLeaves] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedLeave, setSelectedLeave] = useState(null);
  const [affectedClassesModalOpen, setAffectedClassesModalOpen] = useState(false);
  const [affectedData, setAffectedData] = useState(null);
  
  // Choose Faculty modal state
  const [chooseFacultyModalOpen, setChooseFacultyModalOpen] = useState(false);
  const [replacementCandidates, setReplacementCandidates] = useState([]);
  const [selectedReplacementId, setSelectedReplacementId] = useState('');
  const [allFaculty, setAllFaculty] = useState([]);
  const [actionLoading, setActionLoading] = useState(false);
  const [alertFeedback, setAlertFeedback] = useState('');

  const fetchPendingLeaves = async () => {
    try {
      setLoading(true);
      const res = await facultyLeavesApi.getPending();
      setPendingLeaves(res.data);
    } catch (err) {
      console.error("Error fetching pending leaves:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPendingLeaves();
  }, []);

  const handleViewAffected = async (leave) => {
    setSelectedLeave(leave);
    try {
      const res = await facultyLeavesApi.getAffectedClasses(leave.id);
      setAffectedData(res.data);
      setAffectedClassesModalOpen(true);
    } catch (err) {
      alert("Error loading affected classes: " + (err.response?.data?.detail || err.message));
    }
  };

  const handleAcceptReplacement = async (leave) => {
    if (!window.confirm(`Accept AI Suggested Replacement (${leave.suggested_replacement_name}) for ${leave.faculty_name}?`)) {
      return;
    }
    try {
      setActionLoading(true);
      const res = await facultyLeavesApi.acceptReplacement(leave.id);
      setAlertFeedback(`✓ ${res.data.message}`);
      fetchPendingLeaves();
      if (onActionCompleted) onActionCompleted();
    } catch (err) {
      alert("Error accepting replacement: " + (err.response?.data?.detail || err.message));
    } finally {
      setActionLoading(false);
    }
  };

  const handleOpenChooseFaculty = async (leave) => {
    setSelectedLeave(leave);
    try {
      setActionLoading(true);
      const [eligibleRes, facRes] = await Promise.all([
        facultyLeavesApi.getEligibleReplacements(leave.id),
        academicApi.getFaculty()
      ]);
      setReplacementCandidates(eligibleRes.data.candidates || []);
      setAllFaculty(facRes.data);
      if (eligibleRes.data.candidates?.length > 0) {
        setSelectedReplacementId(eligibleRes.data.candidates[0].faculty_id.toString());
      } else if (facRes.data.length > 0) {
        setSelectedReplacementId(facRes.data[0].id.toString());
      }
      setChooseFacultyModalOpen(true);
    } catch (err) {
      alert("Error loading eligible faculty: " + (err.response?.data?.detail || err.message));
    } finally {
      setActionLoading(false);
    }
  };

  const handleConfirmManualAssignment = async () => {
    if (!selectedLeave || !selectedReplacementId) return;
    try {
      setActionLoading(true);
      const res = await facultyLeavesApi.assignManual(selectedLeave.id, {
        replacement_faculty_id: parseInt(selectedReplacementId)
      });
      setAlertFeedback(`✓ ${res.data.message}`);
      setChooseFacultyModalOpen(false);
      fetchPendingLeaves();
      if (onActionCompleted) onActionCompleted();
    } catch (err) {
      alert("Error assigning replacement faculty: " + (err.response?.data?.detail || err.message));
    } finally {
      setActionLoading(false);
    }
  };

  const handleRegenerate = async (leave) => {
    if (!window.confirm(`Run AI Minimal-Churn Partial Regeneration for ${leave.faculty_name}'s absence on ${leave.day}?`)) {
      return;
    }
    try {
      setActionLoading(true);
      const res = await facultyLeavesApi.regenerateAffected(leave.id);
      setAlertFeedback(`✓ ${res.data.message}`);
      fetchPendingLeaves();
      if (onActionCompleted) onActionCompleted();
    } catch (err) {
      alert("Error during partial regeneration: " + (err.response?.data?.detail || err.message));
    } finally {
      setActionLoading(false);
    }
  };

  if (pendingLeaves.length === 0 && !alertFeedback) {
    return null;
  }

  return (
    <div className="space-y-4 animate-fade-in text-slate-800">
      {alertFeedback && (
        <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center justify-between">
          <span>{alertFeedback}</span>
          <button onClick={() => setAlertFeedback('')} className="text-slate-500 hover:text-slate-800 font-bold">✕</button>
        </div>
      )}

      {pendingLeaves.map((leave) => {
        let affectedCount = 0;
        try {
          const arr = JSON.parse(leave.affected_entries_json || '[]');
          affectedCount = arr.length;
        } catch (e) {
          affectedCount = 2;
        }

        return (
          <div 
            key={leave.id}
            className="p-6 rounded-2xl border border-rose-200 bg-rose-50/50 shadow-sm space-y-4 relative overflow-hidden"
          >
            {/* Top Alert Header */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="flex items-start gap-3.5">
                <div className="w-10 h-10 rounded-xl bg-rose-100 border border-rose-200 flex items-center justify-center text-rose-600 flex-shrink-0 mt-0.5">
                  <ShieldAlert className="w-5 h-5" />
                </div>
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-700 font-bold text-[10px] uppercase tracking-wider">
                      Faculty Unavailable
                    </span>
                    <span className="text-xs text-rose-600 font-medium">— timetable adjustment required.</span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900">
                    AI Replacement Suggestion <span className="text-xs font-normal text-slate-500">(Admin View)</span>
                  </h3>
                  <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-600">
                    <span>Faculty: <strong className="text-slate-900 font-bold">{leave.faculty_name}</strong></span>
                    <span>•</span>
                    <span>Date: <strong className="text-slate-900 font-bold">{leave.day}, {leave.leave_date}</strong></span>
                    <span>•</span>
                    <span>Unavailable: <strong className="text-rose-700 font-semibold">{leave.is_full_day ? "Full Day" : `${leave.start_time} – ${leave.end_time}`}</strong></span>
                    <span>•</span>
                    <span>Affected Classes: <strong className="text-rose-700 font-bold">{affectedCount}</strong></span>
                  </div>
                </div>
              </div>

              {/* AI Replacement Pill / Card */}
              {leave.suggested_replacement_name && (
                <div className="p-3.5 rounded-xl bg-white border border-emerald-200 text-xs space-y-1.5 self-start md:self-auto min-w-[240px] shadow-xs">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-1.5 text-[11px] text-purple-700 font-bold">
                      <Sparkles className="w-3.5 h-3.5 text-purple-600" />
                      <span>AI Suggested Replacement</span>
                    </div>
                    <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                      Available ✓
                    </span>
                  </div>
                  <div className="text-sm font-bold text-slate-900">
                    {leave.suggested_replacement_name} <span className="text-xs font-normal text-slate-500">(CSE Department)</span>
                  </div>
                  <p className="text-[11px] text-slate-500">
                    Same course • Suitable department • No conflicts
                  </p>
                </div>
              )}
            </div>

            {/* Action Buttons Toolbar */}
            <div className="pt-3 border-t border-rose-200/80 flex flex-wrap items-center justify-between gap-3">
              <div className="text-xs text-slate-500 font-medium">
                Admin Final Authority:
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  onClick={() => handleViewAffected(leave)}
                  disabled={actionLoading}
                  className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-white hover:bg-slate-50 border border-slate-300 text-xs font-semibold text-slate-700 shadow-xs transition-all"
                >
                  <Eye className="w-3.5 h-3.5 text-blue-600" />
                  <span>View Affected Classes</span>
                </button>

                {leave.suggested_replacement_name && (
                  <button
                    onClick={() => handleAcceptReplacement(leave)}
                    disabled={actionLoading}
                    className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold shadow-sm transition-all"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Accept Replacement</span>
                  </button>
                )}

                <button
                  onClick={() => handleOpenChooseFaculty(leave)}
                  disabled={actionLoading}
                  className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold shadow-sm transition-all"
                >
                  <Users className="w-3.5 h-3.5" />
                  <span>Choose Faculty</span>
                </button>

                <button
                  onClick={() => handleRegenerate(leave)}
                  disabled={actionLoading}
                  className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 text-white text-xs font-bold shadow-sm transition-all"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Regenerate</span>
                </button>
              </div>
            </div>
          </div>
        );
      })}

      {/* Modal: View Affected Classes */}
      <Modal
        isOpen={affectedClassesModalOpen}
        onClose={() => setAffectedClassesModalOpen(false)}
        title={`Affected Timetable Periods (${selectedLeave?.faculty_name || 'Faculty'})`}
      >
        <div className="space-y-4 text-xs text-slate-800">
          <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-slate-700 space-y-1 font-medium">
            <p><strong>Faculty:</strong> {selectedLeave?.faculty_name}</p>
            <p><strong>Date & Day:</strong> {selectedLeave?.day}, {selectedLeave?.leave_date}</p>
            <p><strong>Reason:</strong> {selectedLeave?.reason || "Not specified"}</p>
          </div>

          <div className="rounded-xl border border-slate-200 overflow-hidden">
            <table className="w-full text-left">
              <thead className="bg-slate-50 text-slate-600 font-semibold text-[11px] border-b border-slate-200">
                <tr>
                  <th className="p-3">Period</th>
                  <th className="p-3">Course</th>
                  <th className="p-3">Section</th>
                  <th className="p-3">Room</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 text-slate-700">
                {(!affectedData?.affected_classes || affectedData.affected_classes.length === 0) ? (
                  <tr>
                    <td colSpan={4} className="p-4 text-center text-slate-400">
                      No active class entries scheduled during this timeframe.
                    </td>
                  </tr>
                ) : (
                  affectedData.affected_classes.map((cls, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="p-3 font-mono font-bold text-amber-700">
                        Period {cls.period} ({cls.time || '09:00 - 10:00'})
                      </td>
                      <td className="p-3 font-semibold text-slate-900">
                        {cls.subject_code} - {cls.subject_name}
                      </td>
                      <td className="p-3 text-purple-700 font-mono font-semibold">
                        {cls.class_name}
                      </td>
                      <td className="p-3 text-blue-700 font-mono font-semibold">
                        {cls.room_number || "R201"}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="flex justify-end pt-2">
            <button
              onClick={() => setAffectedClassesModalOpen(false)}
              className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold"
            >
              Close
            </button>
          </div>
        </div>
      </Modal>

      {/* Modal: Choose Faculty Manually */}
      <Modal
        isOpen={chooseFacultyModalOpen}
        onClose={() => setChooseFacultyModalOpen(false)}
        title="Select Replacement Faculty"
      >
        <div className="space-y-4 text-xs text-slate-800">
          <p className="text-slate-600">
            Select an available faculty member to cover {selectedLeave?.faculty_name}'s affected classes on {selectedLeave?.day}.
          </p>

          <div>
            <label className="block text-slate-700 mb-1 font-semibold">Eligible Faculty Candidates (AI Evaluated)</label>
            <select
              value={selectedReplacementId}
              onChange={e => setSelectedReplacementId(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2.5 text-slate-900 font-medium focus:bg-white focus:border-blue-500 focus:outline-none"
            >
              {replacementCandidates.length > 0 && (
                <optgroup label="✨ Top Compatible Candidates">
                  {replacementCandidates.map(c => (
                    <option key={c.faculty_id} value={c.faculty_id}>
                      {c.name} ({c.department_code}) — Score: {c.score} • {c.teaching_status}
                    </option>
                  ))}
                </optgroup>
              )}
              <optgroup label="All Department Faculty">
                {allFaculty.map(f => (
                  <option key={f.id} value={f.id}>
                    {f.name} ({f.department_code}) — {f.designation}
                  </option>
                ))}
              </optgroup>
            </select>
          </div>

          <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 text-blue-800 text-[11px]">
            Admin manual assignment will immediately update official timetable entries and notify the faculty member.
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={() => setChooseFacultyModalOpen(false)}
              className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={handleConfirmManualAssignment}
              disabled={actionLoading}
              className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold transition-all shadow-sm flex items-center gap-2"
            >
              {actionLoading && <Loader2 className="w-4 h-4 animate-spin" />}
              <span>Assign Selected Faculty</span>
            </button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

