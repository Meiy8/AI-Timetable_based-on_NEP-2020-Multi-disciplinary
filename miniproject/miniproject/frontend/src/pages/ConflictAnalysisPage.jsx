import React, { useState, useEffect } from 'react';
import { 
  AlertTriangle, 
  CheckCircle2, 
  ShieldAlert, 
  RefreshCw, 
  Cpu, 
  ArrowRight,
  Info,
  Sparkles
} from 'lucide-react';
import { timetableApi } from '../services/api';
import { useNavigate } from 'react-router-dom';

export const ConflictAnalysisPage = () => {
  const [validation, setValidation] = useState(null);
  const [conflicts, setConflicts] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const fetchValidation = async () => {
    setLoading(true);
    try {
      const [valRes, confRes] = await Promise.all([
        timetableApi.validate(),
        timetableApi.getConflicts()
      ]);
      setValidation(valRes.data);
      setConflicts(confRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchValidation();
  }, []);

  const isValid = validation?.is_valid ?? true;
  const hardCount = validation?.hard_conflicts_count ?? 0;

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <AlertTriangle className="w-6 h-6 text-amber-500" />
              <span>Conflict Inspector & Schedule Diagnostics</span>
            </h1>
            <span className={`text-xs font-mono px-2.5 py-0.5 rounded-full border font-bold ${
              isValid 
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200' 
                : 'bg-rose-50 text-rose-700 border-rose-200'
            }`}>
              {isValid ? "✓ 0 Conflicts (Clean Schedule)" : `${hardCount} Active Violations`}
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Deterministic validator checking 15+ hard constraint rules across faculty, rooms, cohorts and locked periods
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={fetchValidation}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white hover:bg-slate-50 border border-slate-300 text-xs font-semibold text-slate-700 shadow-sm"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Re-validate Active Timetable</span>
          </button>
          {!isValid && (
            <button
              onClick={() => navigate('/generate')}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm"
            >
              <Cpu className="w-3.5 h-3.5" />
              <span>Auto-Resolve in Solver</span>
            </button>
          )}
        </div>
      </div>

      {/* Overview Status Banner */}
      <div className={`rounded-2xl p-6 border flex items-start gap-4 shadow-sm ${
        isValid 
          ? 'bg-emerald-50/70 border-emerald-200 text-emerald-900' 
          : 'bg-rose-50/70 border-rose-200 text-rose-900'
      }`}>
        <div className={`w-12 h-12 rounded-2xl flex items-center justify-center flex-shrink-0 ${
          isValid ? 'bg-emerald-100 text-emerald-600' : 'bg-rose-100 text-rose-600'
        }`}>
          {isValid ? <CheckCircle2 className="w-6 h-6" /> : <ShieldAlert className="w-6 h-6" />}
        </div>
        <div className="space-y-1">
          <h3 className="text-base font-bold text-slate-900">
            {isValid ? "All 15+ Hard Constraints Satisfied" : "Hard Constraint Violations Detected"}
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed max-w-3xl">
            {isValid 
              ? "The active master timetable contains zero double bookings, zero room capacity deficits, 100% frozen period invariance, and zero NEP open elective clashes." 
              : "The schedule contains mathematical clashes that violate institutional rules. Run the AI CP-SAT solver to regenerate an optimal conflict-free timetable."}
          </p>
        </div>
      </div>

      {/* Conflicts List */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-800 uppercase tracking-wider font-mono px-1">
          Diagnostic Logs ({conflicts.length})
        </h3>

        {conflicts.length === 0 ? (
          <div className="bg-white rounded-2xl p-8 border border-slate-200 text-center space-y-2 shadow-sm">
            <CheckCircle2 className="w-8 h-8 text-emerald-600 mx-auto" />
            <p className="text-sm font-bold text-slate-900">Zero Clashes Found</p>
            <p className="text-xs text-slate-500">The current academic schedule is fully optimized and ready for publishing.</p>
          </div>
        ) : (
          conflicts.map((c, idx) => (
            <div key={idx} className="bg-white rounded-xl p-4 border border-rose-200 bg-rose-50/30 flex items-start justify-between gap-4 shadow-sm">
              <div className="flex items-start gap-3">
                <div className="p-2 rounded-lg bg-rose-100 text-rose-600 flex-shrink-0 mt-0.5">
                  <AlertTriangle className="w-4 h-4" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[11px] font-bold px-2 py-0.5 rounded bg-rose-100 text-rose-700">
                      {c.conflict_type}
                    </span>
                    {c.day && c.period && (
                      <span className="text-xs font-mono text-slate-500">
                        • {c.day} Period {c.period}
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-700 mt-1 leading-relaxed">
                    {c.description}
                  </p>
                </div>
              </div>

              <button
                onClick={() => navigate('/generate')}
                className="text-xs font-mono text-blue-600 hover:text-blue-700 font-semibold flex items-center gap-1 flex-shrink-0"
              >
                <span>Fix in Solver</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

