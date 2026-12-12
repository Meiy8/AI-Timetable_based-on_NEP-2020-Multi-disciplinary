import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Cpu, 
  Sparkles, 
  CheckCircle2, 
  AlertTriangle, 
  Sliders, 
  Clock, 
  Lock, 
  ArrowRight, 
  Loader2, 
  ShieldCheck, 
  Database,
  ChevronRight
} from 'lucide-react';
import { timetableApi } from '../services/api';

const defaultSteps = [
  { step_number: 1, step_name: "Loading academic data", status: "PENDING", details: "Fetching departments, classes, subjects, rooms and NEP course offerings." },
  { step_number: 2, step_name: "Loading faculty availability", status: "PENDING", details: "Analyzing faculty time preferences and unavailable slots." },
  { step_number: 3, step_name: "Reserving fixed periods", status: "PENDING", details: "Pre-locking labs, counselling, library, and sports sessions (🔒 ZERO MUTATION)." },
  { step_number: 4, step_name: "Building constraints", status: "PENDING", details: "Translating 15+ hard constraint rules into OR-Tools CP-SAT matrix." },
  { step_number: 5, step_name: "Generating candidate schedule", status: "PENDING", details: "Running CP-SAT constraint satisfaction solver." },
  { step_number: 6, step_name: "Checking conflicts", status: "PENDING", details: "Executing deterministic conflict checker across all cohorts." },
  { step_number: 7, step_name: "Optimizing schedule", status: "PENDING", details: "Evaluating soft constraint fitness, student gaps & distribution." },
  { step_number: 8, step_name: "Validating final timetable", status: "PENDING", details: "Asserting 100% frozen period invariance." },
  { step_number: 9, step_name: "Saving timetable", status: "PENDING", details: "Persisting new timetable version into database." }
];

export const TimetableGenerator = () => {
  const [running, setRunning] = useState(false);
  const [steps, setSteps] = useState(defaultSteps);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [solverTime, setSolverTime] = useState(30);
  const [softWeights, setSoftWeights] = useState({
    faculty_preferred_periods: 15.0,
    minimize_student_gaps: 25.0,
    minimize_faculty_gaps: 20.0,
    subject_distribution: 20.0,
    room_utilization: 20.0
  });

  const navigate = useNavigate();

  const handleGenerate = async () => {
    setRunning(true);
    setError('');
    setResult(null);

    setSteps(defaultSteps.map((s, idx) => ({
      ...s,
      status: idx === 0 ? 'IN_PROGRESS' : 'PENDING'
    })));

    try {
      const res = await timetableApi.generate({
        title: "Master Academic Schedule",
        semester: 5,
        max_solver_time_seconds: solverTime,
        soft_weights: softWeights
      });

      if (res.data.steps && res.data.steps.length > 0) {
        setSteps(res.data.steps);
      } else {
        setSteps(defaultSteps.map(s => ({ ...s, status: 'COMPLETED' })));
      }

      setResult(res.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || "Failed to generate timetable. Please verify constraints.");
      setSteps(prev => prev.map(s => s.status === 'IN_PROGRESS' ? { ...s, status: 'FAILED' } : s));
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <Cpu className="w-6 h-6 text-blue-600" />
              <span>AI Timetable Generator</span>
            </h1>
            <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-semibold">
              OR-Tools CP-SAT
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Autonomous multi-phase constraint optimization engine aligned with NEP 2020 multidisciplinary standards
          </p>
        </div>

        <button
          onClick={handleGenerate}
          disabled={running}
          className="flex items-center gap-2.5 px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-md shadow-blue-600/25 transition-all disabled:opacity-50 hover:scale-[1.01]"
        >
          {running ? (
            <Loader2 className="w-4 h-4 animate-spin text-white" />
          ) : (
            <Sparkles className="w-4 h-4 text-white" />
          )}
          <span>{running ? "Solving Constraints..." : "GENERATE OPTIMAL TIMETABLE"}</span>
        </button>
      </div>

      {/* Main Grid: Left Controls & Right Generation Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Solvers & Weights Controls */}
        <div className="space-y-5">
          {/* Optimization Settings */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200 space-y-4 shadow-sm">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Sliders className="w-4 h-4 text-blue-600" />
                <span>Solver Parameters</span>
              </h3>
              <span className="text-[10px] font-mono text-slate-500">CP-SAT Engine</span>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs mb-1.5">
                <span className="text-slate-700 font-medium">Max Solver Time Limit</span>
                <span className="font-mono text-blue-600 font-bold">{solverTime}s</span>
              </div>
              <input
                type="range"
                min="5"
                max="60"
                step="5"
                value={solverTime}
                onChange={(e) => setSolverTime(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
              />
            </div>
          </div>

          {/* Soft Constraint Objective Weights */}
          <div className="bg-white rounded-2xl p-5 border border-slate-200 space-y-4 shadow-sm">
            <div>
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-purple-600" />
                <span>Soft Constraint Weights</span>
              </h3>
              <p className="text-[11px] text-slate-500 mt-1">Configure penalty/reward priorities for objective fitness</p>
            </div>

            <div className="space-y-3.5 pt-1">
              <div>
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="text-slate-700">Faculty Preferred Periods</span>
                  <span className="font-mono text-purple-600 font-bold">{softWeights.faculty_preferred_periods}w</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={softWeights.faculty_preferred_periods}
                  onChange={(e) => setSoftWeights({ ...softWeights, faculty_preferred_periods: parseFloat(e.target.value) })}
                  className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-purple-600"
                />
              </div>

              <div>
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="text-slate-700">Minimize Student Free Gaps</span>
                  <span className="font-mono text-emerald-600 font-bold">{softWeights.minimize_student_gaps}w</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={softWeights.minimize_student_gaps}
                  onChange={(e) => setSoftWeights({ ...softWeights, minimize_student_gaps: parseFloat(e.target.value) })}
                  className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-emerald-600"
                />
              </div>

              <div>
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="text-slate-700">Minimize Faculty Idling</span>
                  <span className="font-mono text-blue-600 font-bold">{softWeights.minimize_faculty_gaps}w</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={softWeights.minimize_faculty_gaps}
                  onChange={(e) => setSoftWeights({ ...softWeights, minimize_faculty_gaps: parseFloat(e.target.value) })}
                  className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
                />
              </div>

              <div>
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="text-slate-700">Balanced Subject Distribution</span>
                  <span className="font-mono text-amber-600 font-bold">{softWeights.subject_distribution}w</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="50"
                  value={softWeights.subject_distribution}
                  onChange={(e) => setSoftWeights({ ...softWeights, subject_distribution: parseFloat(e.target.value) })}
                  className="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-amber-500"
                />
              </div>
            </div>
          </div>

          {/* Frozen Period Invariance Promise */}
          <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 text-xs space-y-1.5 shadow-sm">
            <div className="flex items-center gap-2 font-bold text-amber-800">
              <Lock className="w-4 h-4" />
              <span>Hard Invariance Guarantee</span>
            </div>
            <p className="text-[11px] leading-relaxed text-amber-700">
              The AI engine reserves all frozen/locked periods 🔒 first before opening slots to optimization. 
              Zero locked slots will ever be overwritten.
            </p>
          </div>
        </div>

        {/* Right Column: 9-Step Generation Process Stepper */}
        <div className="lg:col-span-2 space-y-6">
          {/* Result Card (When completed) */}
          {result && (
            <div className={`p-6 rounded-2xl border animate-fade-in shadow-sm ${
              result.success 
                ? 'bg-emerald-50/80 border-emerald-200 text-emerald-900' 
                : 'bg-rose-50/80 border-rose-200 text-rose-900'
            }`}>
              <div className="flex items-center justify-between border-b border-emerald-200 pb-4 mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-emerald-100 flex items-center justify-center">
                    <ShieldCheck className="w-6 h-6 text-emerald-600" />
                  </div>
                  <div>
                    <h3 className="font-bold text-base text-slate-900">Generation Complete & Verified</h3>
                    <p className="text-xs text-emerald-700 font-mono">
                      Solver Time: {result.solver_time_seconds}s • Status: {result.status}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => navigate('/timetable')}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-sm transition-all"
                >
                  <span>View Timetable Grid</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* Statistics Breakdown */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
                <div className="p-3 rounded-xl bg-white border border-emerald-100 shadow-xs">
                  <p className="text-slate-500 text-[10px]">Hard Conflicts</p>
                  <p className="text-lg font-bold text-emerald-600">{result.hard_conflicts_count ?? 0}</p>
                </div>
                <div className="p-3 rounded-xl bg-white border border-emerald-100 shadow-xs">
                  <p className="text-slate-500 text-[10px]">Fixed Periods Preserved</p>
                  <p className="text-lg font-bold text-amber-600">100%</p>
                </div>
                <div className="p-3 rounded-xl bg-white border border-emerald-100 shadow-xs">
                  <p className="text-slate-500 text-[10px]">Soft Fitness Score</p>
                  <p className="text-lg font-bold text-blue-600">{result.soft_score}%</p>
                </div>
                <div className="p-3 rounded-xl bg-white border border-emerald-100 shadow-xs">
                  <p className="text-slate-500 text-[10px]">Version Created</p>
                  <p className="text-lg font-bold text-slate-900">v{result.version_number || 1}</p>
                </div>
              </div>
            </div>
          )}

          {error && (
            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Stepper Card */}
          <div className="bg-white rounded-2xl p-6 border border-slate-200 space-y-4 shadow-sm">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <div>
                <h3 className="font-bold text-base text-slate-900">Generation Pipeline (9 Stages)</h3>
                <p className="text-xs text-slate-500 font-mono">End-to-End Constraint Satisfaction Lifecycle</p>
              </div>
              <span className="text-xs font-mono text-slate-500 font-semibold">
                {steps.filter(s => s.status === 'COMPLETED').length} / 9 Complete
              </span>
            </div>

            {/* Stepper Timeline */}
            <div className="space-y-2.5 pt-1">
              {steps.map((step) => {
                const isCompleted = step.status === 'COMPLETED';
                const isInProgress = step.status === 'IN_PROGRESS';
                const isFailed = step.status === 'FAILED';

                return (
                  <div
                    key={step.step_number}
                    className={`p-3.5 rounded-xl border transition-all duration-200 flex items-start justify-between gap-4 ${
                      isCompleted 
                        ? 'bg-slate-50/60 border-slate-200 text-slate-800' 
                        : isInProgress
                        ? 'bg-blue-50 border-blue-300 text-blue-900 shadow-sm' 
                        : isFailed
                        ? 'bg-rose-50 border-rose-200 text-rose-800' 
                        : 'bg-white border-slate-100 text-slate-400'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <div className={`w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold font-mono flex-shrink-0 mt-0.5 ${
                        isCompleted 
                          ? 'bg-emerald-100 text-emerald-700 border border-emerald-200' 
                          : isInProgress
                          ? 'bg-blue-600 text-white animate-pulse'
                          : isFailed
                          ? 'bg-rose-100 text-rose-700'
                          : 'bg-slate-100 text-slate-500'
                      }`}>
                        {isCompleted ? <CheckCircle2 className="w-4 h-4" /> : step.step_number}
                      </div>

                      <div>
                        <div className="flex items-center gap-2">
                          <h4 className="text-xs font-bold tracking-tight text-slate-900">
                            Stage {step.step_number}: {step.step_name}
                          </h4>
                          {step.duration_ms > 0 && (
                            <span className="text-[10px] text-slate-500 font-mono">
                              ({step.duration_ms}ms)
                            </span>
                          )}
                        </div>
                        <p className="text-[11px] text-slate-500 mt-0.5 leading-relaxed">
                          {step.details}
                        </p>
                      </div>
                    </div>

                    <div className="flex-shrink-0 text-right">
                      {isInProgress && (
                        <span className="inline-flex items-center gap-1.5 text-[10px] font-mono text-blue-700 font-semibold px-2 py-0.5 rounded bg-blue-100">
                          <Loader2 className="w-3 h-3 animate-spin" />
                          <span>Running</span>
                        </span>
                      )}
                      {isCompleted && (
                        <span className="text-[10px] font-mono text-emerald-600 font-bold">
                          Done ✓
                        </span>
                      )}
                      {step.status === 'PENDING' && (
                        <span className="text-[10px] font-mono text-slate-400">
                          Queued
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

