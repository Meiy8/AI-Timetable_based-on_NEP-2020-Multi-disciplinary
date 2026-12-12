import React, { useState, useEffect } from 'react';
import { 
  Clock, 
  Users, 
  CheckCircle2, 
  XCircle, 
  Star, 
  Sparkles, 
  Save, 
  RefreshCw, 
  AlertTriangle,
  Info
} from 'lucide-react';
import { academicApi, availabilityApi, timetableApi } from '../services/api';

export const FacultyAvailabilityPage = () => {
  const [facultyList, setFacultyList] = useState([]);
  const [selectedFacultyId, setSelectedFacultyId] = useState('');
  const [matrix, setMatrix] = useState({}); // matrix[day][period] = { is_available, is_preferred, reason }
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [regenResult, setRegenResult] = useState(null);

  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const periods = [1, 2, 3, 4, 5, 6, 7, 8];

  useEffect(() => {
    const fetchFaculty = async () => {
      try {
        const res = await academicApi.getFaculty();
        setFacultyList(res.data);
        if (res.data.length > 0) {
          setSelectedFacultyId(res.data[0].id.toString());
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchFaculty();
  }, []);

  const loadAvailability = async (fId) => {
    try {
      const res = await availabilityApi.getFacultyAvailability(fId);
      const newMat = {};
      days.forEach(d => {
        newMat[d] = {};
        periods.forEach(p => {
          newMat[d][p] = { is_available: true, is_preferred: false, reason: '' };
        });
      });

      res.data.forEach(item => {
        if (newMat[item.day]) {
          newMat[item.day][item.period] = {
            is_available: item.is_available,
            is_preferred: item.is_preferred,
            reason: item.reason || ''
          };
        }
      });
      setMatrix(newMat);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    if (selectedFacultyId) {
      loadAvailability(selectedFacultyId);
      setRegenResult(null);
      setMessage('');
    }
  }, [selectedFacultyId]);

  const toggleSlot = (day, period) => {
    const current = matrix[day]?.[period] || { is_available: true, is_preferred: false };
    
    // Cycle: Available -> Preferred (Star) -> Unavailable -> Available
    let nextAvail = true;
    let nextPref = false;

    if (current.is_available && !current.is_preferred) {
      nextAvail = true;
      nextPref = true;
    } else if (current.is_available && current.is_preferred) {
      nextAvail = false;
      nextPref = false;
    } else {
      nextAvail = true;
      nextPref = false;
    }

    setMatrix({
      ...matrix,
      [day]: {
        ...matrix[day],
        [period]: {
          ...current,
          is_available: nextAvail,
          is_preferred: nextPref
        }
      }
    });
  };

  const handleSave = async () => {
    setSaving(true);
    setMessage('');
    try {
      const availList = [];
      days.forEach(day => {
        periods.forEach(period => {
          const item = matrix[day]?.[period];
          if (item) {
            availList.push({
              day,
              period,
              is_available: item.is_available,
              is_preferred: item.is_preferred,
              reason: item.reason
            });
          }
        });
      });

      await availabilityApi.updateFacultyBatch({
        faculty_id: parseInt(selectedFacultyId),
        availabilities: availList
      });

      setMessage('Availability matrix saved successfully!');
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      alert("Save error: " + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const handlePartialRegenerate = async (day, period) => {
    const facObj = facultyList.find(f => f.id.toString() === selectedFacultyId);
    if (!window.confirm(`Trigger smart partial regeneration for ${facObj?.name} on ${day} Period ${period}?\n\nThis will preserve all locked periods and unaffected slots with minimal schedule churn.`)) {
      return;
    }

    try {
      setSaving(true);
      const res = await timetableApi.regenerate({
        affected_faculty_id: parseInt(selectedFacultyId),
        unavailable_day: day,
        unavailable_period: period,
        reason: `Faculty ${facObj?.name} marked unavailable on ${day} P${period}`,
        preserve_unaffected: true
      });
      setRegenResult(res.data);
      loadAvailability(selectedFacultyId);
    } catch (err) {
      alert("Partial regeneration error: " + (err.response?.data?.detail || err.message));
    } finally {
      setSaving(false);
    }
  };

  const currentFaculty = facultyList.find(f => f.id.toString() === selectedFacultyId);

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <Clock className="w-6 h-6 text-blue-600" />
              <span>Faculty Availability & Preferences</span>
            </h1>
            <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-semibold">
              Interactive Matrix
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Click slots to cycle: Available ✓ → Preferred ⭐ → Unavailable ✗. Test intelligent partial regeneration.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleSave}
            disabled={saving}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-600/20 transition-all disabled:opacity-50"
          >
            <Save className="w-4 h-4" />
            <span>{saving ? "Saving Matrix..." : "Save Availability"}</span>
          </button>
        </div>
      </div>

      {/* Partial Regeneration Result Banner */}
      {regenResult && (
        <div className="p-5 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 animate-fade-in flex items-center justify-between shadow-sm">
          <div className="flex items-center gap-3">
            <CheckCircle2 className="w-6 h-6 text-emerald-600 flex-shrink-0" />
            <div>
              <h4 className="font-bold text-sm text-slate-900">Smart Partial Regeneration Successful</h4>
              <p className="text-xs text-emerald-700 font-mono mt-0.5">{regenResult.message}</p>
            </div>
          </div>
          <span className="px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 text-xs font-mono font-bold">
            v{regenResult.version_number} Created
          </span>
        </div>
      )}

      {message && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-medium">
          {message}
        </div>
      )}

      {/* Faculty Selector & Profile Info */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 shadow-sm">
        <div className="flex items-center gap-3 w-full md:w-auto">
          <div className="w-10 h-10 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center flex-shrink-0 text-blue-600">
            <Users className="w-5 h-5" />
          </div>
          <div>
            <label className="block text-[10px] font-mono text-slate-500 uppercase tracking-wider">Select Faculty Member</label>
            <select
              value={selectedFacultyId}
              onChange={(e) => setSelectedFacultyId(e.target.value)}
              className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-1.5 text-sm font-semibold text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none mt-0.5"
            >
              {facultyList.map(f => (
                <option key={f.id} value={f.id}>{f.name} ({f.department_code || 'Faculty'}) - {f.designation}</option>
              ))}
            </select>
          </div>
        </div>

        {currentFaculty && (
          <div className="flex flex-wrap items-center gap-4 text-xs font-mono text-slate-600">
            <span className="px-3 py-1 rounded-lg bg-slate-50 border border-slate-200">
              Max Daily: <b className="text-blue-600">{currentFaculty.max_periods_per_day} Periods</b>
            </span>
            <span className="px-3 py-1 rounded-lg bg-slate-50 border border-slate-200">
              Max Weekly: <b className="text-purple-600">{currentFaculty.max_periods_per_week} Periods</b>
            </span>
          </div>
        )}
      </div>

      {/* Interactive Matrix Grid */}
      <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-center border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 font-mono text-slate-600 uppercase tracking-wider">
                <th className="p-4 text-left w-32 border-r border-slate-200">Day</th>
                {periods.map(p => (
                  <th key={p} className="p-3 border-r border-slate-200 last:border-r-0 min-w-[100px]">
                    Period {p}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {days.map(day => (
                <tr key={day} className="hover:bg-slate-50/60 transition-colors">
                  <td className="p-4 text-left font-bold text-slate-800 border-r border-slate-200 bg-slate-50/70">
                    {day}
                  </td>
                  {periods.map(period => {
                    const slot = matrix[day]?.[period] || { is_available: true, is_preferred: false };
                    const isAvail = slot.is_available;
                    const isPref = slot.is_preferred;

                    return (
                      <td key={period} className="p-2 border-r border-slate-200 last:border-r-0">
                        <div className="space-y-1.5">
                          <button
                            onClick={() => toggleSlot(day, period)}
                            className={`w-full py-2.5 px-2 rounded-xl text-xs font-semibold flex flex-col items-center justify-center gap-1 transition-all ${
                              !isAvail 
                                ? 'bg-rose-50 border border-rose-200 text-rose-700 shadow-xs' 
                                : isPref
                                ? 'bg-purple-50 border border-purple-200 text-purple-700 shadow-xs'
                                : 'bg-emerald-50 border border-emerald-200 text-emerald-700'
                            }`}
                          >
                            {!isAvail ? (
                              <>
                                <XCircle className="w-4 h-4 text-rose-500" />
                                <span className="text-[10px] font-mono">Unavailable</span>
                              </>
                            ) : isPref ? (
                              <>
                                <Star className="w-4 h-4 text-amber-500 fill-amber-400" />
                                <span className="text-[10px] font-mono">Preferred ⭐</span>
                              </>
                            ) : (
                              <>
                                <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                                <span className="text-[10px] font-mono">Available</span>
                              </>
                            )}
                          </button>

                          {!isAvail && (
                            <button
                              onClick={() => handlePartialRegenerate(day, period)}
                              className="w-full text-[9px] font-mono py-1 rounded bg-slate-100 hover:bg-slate-200 text-blue-700 border border-slate-200 font-semibold"
                              title="Smart Partial Regeneration: Re-optimize this slot while preserving everything else"
                            >
                              Regenerate
                            </button>
                          )}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

