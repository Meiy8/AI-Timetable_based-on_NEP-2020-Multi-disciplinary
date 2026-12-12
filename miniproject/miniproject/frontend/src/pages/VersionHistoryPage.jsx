import React, { useState, useEffect } from 'react';
import { 
  History, 
  RotateCcw, 
  CheckCircle2, 
  Cpu, 
  Calendar, 
  Clock, 
  Sparkles, 
  FileSpreadsheet,
  ArrowRight
} from 'lucide-react';
import { timetableApi } from '../services/api';
import { useNavigate } from 'react-router-dom';

export const VersionHistoryPage = () => {
  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [restoringId, setRestoringId] = useState(null);
  const [message, setMessage] = useState('');
  const navigate = useNavigate();

  const fetchVersions = async () => {
    setLoading(true);
    try {
      const res = await timetableApi.getVersions();
      setVersions(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVersions();
  }, []);

  const handleRestore = async (vId, vNum) => {
    if (window.confirm(`Restore Version ${vNum} as the active master timetable?`)) {
      setRestoringId(vId);
      try {
        const res = await timetableApi.restoreVersion(vId);
        setMessage(res.data.message);
        fetchVersions();
        setTimeout(() => setMessage(''), 3000);
      } catch (err) {
        alert("Restore error: " + (err.response?.data?.detail || err.message));
      } finally {
        setRestoringId(null);
      }
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <History className="w-6 h-6 text-blue-600" />
              <span>Timetable Version History & Rollback</span>
            </h1>
            <span className="text-xs font-mono font-bold px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
              Audit Trail
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Historical snapshot repository. Never lose a previous schedule; compare metrics and restore with 1-click.
          </p>
        </div>
      </div>

      {message && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-medium animate-fade-in">
          {message}
        </div>
      )}

      {/* Version Cards Grid */}
      <div className="space-y-4">
        {versions.length === 0 ? (
          <div className="bg-white rounded-2xl p-8 border border-slate-200 shadow-sm text-center text-slate-400 font-mono">
            No versions generated yet. Go to "Generate Timetable" to create your first schedule.
          </div>
        ) : (
          versions.map((ver) => (
            <div
              key={ver.id}
              className={`rounded-2xl p-6 border transition-all ${
                ver.is_active 
                  ? 'bg-blue-50/40 border-blue-300 shadow-md shadow-blue-500/5' 
                  : 'bg-white border-slate-200 shadow-sm hover:shadow-md'
              }`}
            >
              <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2.5">
                    <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 text-slate-800">
                      v{ver.version_number}
                    </span>
                    <h3 className="text-base font-bold text-slate-900">{ver.title}</h3>
                    {ver.is_active && (
                      <span className="px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-mono text-[10px] font-bold">
                        ACTIVE MASTER
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-500 max-w-2xl">
                    {ver.description || "Generated via OR-Tools CP-SAT"}
                  </p>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-3 flex-shrink-0">
                  <button
                    onClick={() => navigate(`/timetable?version_id=${ver.id}`)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-medium text-slate-700 hover:text-slate-900 transition-colors"
                  >
                    <span>View Grid</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>

                  {!ver.is_active && (
                    <button
                      onClick={() => handleRestore(ver.id, ver.version_number)}
                      disabled={restoringId === ver.id}
                      className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-md shadow-blue-500/20 transition-all disabled:opacity-50"
                    >
                      <RotateCcw className={`w-3.5 h-3.5 ${restoringId === ver.id ? 'animate-spin' : ''}`} />
                      <span>Restore This Version</span>
                    </button>
                  )}
                </div>
              </div>

              {/* Version Metrics */}
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 mt-4 pt-4 border-t border-slate-100 text-xs font-mono">
                <div>
                  <span className="text-slate-400 text-[10px] block font-sans">HARD CONFLICTS</span>
                  <span className="font-bold text-emerald-600">{ver.hard_conflicts_count}</span>
                </div>
                <div>
                  <span className="text-slate-400 text-[10px] block font-sans">SOFT FITNESS</span>
                  <span className="font-bold text-blue-600">{ver.soft_fitness_score}%</span>
                </div>
                <div>
                  <span className="text-slate-400 text-[10px] block font-sans">SCHEDULED SLOTS</span>
                  <span className="font-bold text-slate-900">{ver.total_slots_scheduled}</span>
                </div>
                <div>
                  <span className="text-slate-400 text-[10px] block font-sans">FIXED PERIODS</span>
                  <span className="font-bold text-amber-600">{ver.fixed_periods_count} 🔒</span>
                </div>
                <div>
                  <span className="text-slate-400 text-[10px] block font-sans">GENERATED AT</span>
                  <span className="text-slate-600">{new Date(ver.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

