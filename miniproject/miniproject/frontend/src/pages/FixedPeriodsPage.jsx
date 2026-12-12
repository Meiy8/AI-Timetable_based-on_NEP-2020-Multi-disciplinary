import React, { useState, useEffect } from 'react';
import { 
  Lock, 
  Unlock, 
  Plus, 
  Trash2, 
  Edit, 
  ShieldAlert, 
  Clock, 
  Building2, 
  GraduationCap, 
  DoorOpen, 
  Users, 
  Sparkles,
  CheckCircle2,
  AlertCircle
} from 'lucide-react';
import { fixedPeriodsApi, academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const FixedPeriodsPage = () => {
  const [fixedPeriods, setFixedPeriods] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [classes, setClasses] = useState([]);
  const [faculty, setFaculty] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editId, setEditId] = useState(null);
  const [formData, setFormData] = useState({
    department_id: '',
    class_id: '',
    day: 'Monday',
    period: 1,
    activity_type: 'Laboratory',
    subject_id: '',
    faculty_id: '',
    room_id: '',
    description: '',
    is_locked: true
  });
  const [errorMsg, setErrorMsg] = useState('');

  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const periods = [1, 2, 3, 4, 5, 6, 7, 8];
  const activityTypes = [
    "Laboratory", 
    "Counselling", 
    "Library", 
    "Sports", 
    "Seminar", 
    "Placement Training", 
    "Club Activity", 
    "Lunch Break", 
    "Institutional Activity", 
    "Custom"
  ];

  const fetchData = async () => {
    setLoading(true);
    try {
      const [fpRes, deptRes, clsRes, facRes, rmRes, subjRes] = await Promise.all([
        fixedPeriodsApi.getAll(),
        academicApi.getDepartments(),
        academicApi.getClasses(),
        academicApi.getFaculty(),
        academicApi.getRooms(),
        academicApi.getSubjects()
      ]);
      setFixedPeriods(fpRes.data);
      setDepartments(deptRes.data);
      setClasses(clsRes.data);
      setFaculty(facRes.data);
      setRooms(rmRes.data);
      setSubjects(subjRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const openCreateModal = () => {
    setEditId(null);
    setFormData({
      department_id: departments[0]?.id || '',
      class_id: classes[0]?.id || '',
      day: 'Monday',
      period: 1,
      activity_type: 'Laboratory',
      subject_id: '',
      faculty_id: '',
      room_id: '',
      description: '',
      is_locked: true
    });
    setErrorMsg('');
    setIsModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    try {
      const payload = {
        ...formData,
        department_id: formData.department_id ? parseInt(formData.department_id) : null,
        class_id: formData.class_id ? parseInt(formData.class_id) : null,
        period: parseInt(formData.period),
        subject_id: formData.subject_id ? parseInt(formData.subject_id) : null,
        faculty_id: formData.faculty_id ? parseInt(formData.faculty_id) : null,
        room_id: formData.room_id ? parseInt(formData.room_id) : null,
      };

      if (editId) {
        await fixedPeriodsApi.update(editId, payload);
      } else {
        await fixedPeriodsApi.create(payload);
      }

      setIsModalOpen(false);
      fetchData();
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || "Error saving fixed period");
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm("Are you sure you want to remove this fixed period? The slot will become available for AI scheduling.")) {
      try {
        await fixedPeriodsApi.delete(id);
        fetchData();
      } catch (err) {
        alert(err.response?.data?.detail || "Delete error");
      }
    }
  };

  const handleToggleLock = async (fp) => {
    try {
      await fixedPeriodsApi.update(fp.id, { is_locked: !fp.is_locked });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || "Lock update error");
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <Lock className="w-6 h-6 text-amber-600" />
              <span>Fixed & Locked Periods Manager</span>
            </h1>
            <span className="text-xs font-mono font-bold px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
              🔒 Invariance Guaranteed
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Freeze dedicated periods (Labs, Counselling, Library, Sports, Seminars). The AI generator will NEVER modify or shift locked slots.
          </p>
        </div>

        <button
          onClick={openCreateModal}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-600 text-slate-950 font-bold text-xs shadow-md shadow-amber-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Lock New Period</span>
        </button>
      </div>

      {/* Rules Banner */}
      <div className="bg-amber-50/70 rounded-2xl p-5 border border-amber-200 flex items-start gap-4 shadow-sm">
        <div className="w-10 h-10 rounded-xl bg-amber-100 border border-amber-200 flex items-center justify-center flex-shrink-0">
          <ShieldAlert className="w-5 h-5 text-amber-600" />
        </div>
        <div className="space-y-1">
          <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
            <span>Hard Constraint Enforcement Policy</span>
          </h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Locked periods are loaded FIRST by the constraint engine and strictly reserved. All non-fixed decision variables at these slots are clamped to 0.
            Before saving any timetable, the generator runs a 100% invariance check. If any locked period is altered, generation is automatically rejected.
          </p>
        </div>
      </div>

      {/* Fixed Periods Cards / Table */}
      <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="p-4">Status</th>
                <th className="p-4">Day & Period</th>
                <th className="p-4">Activity Type</th>
                <th className="p-4">Class / Cohort</th>
                <th className="p-4">Faculty & Subject</th>
                <th className="p-4">Assigned Room</th>
                <th className="p-4">Description</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-xs">
              {fixedPeriods.length === 0 ? (
                <tr>
                  <td colSpan="8" className="p-8 text-center text-slate-400 font-mono">
                    No fixed periods registered. Click "Lock New Period" to freeze a slot.
                  </td>
                </tr>
              ) : (
                fixedPeriods.map((fp) => (
                  <tr key={fp.id} className="hover:bg-slate-50/80 transition-colors">
                    {/* Status / Lock */}
                    <td className="p-4">
                      <button
                        onClick={() => handleToggleLock(fp)}
                        className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg font-mono text-[11px] font-bold border transition-all ${
                          fp.is_locked 
                            ? 'bg-amber-50 text-amber-700 border-amber-200 hover:bg-amber-100' 
                            : 'bg-slate-100 text-slate-600 border-slate-200 hover:bg-slate-200'
                        }`}
                        title={fp.is_locked ? "Click to unlock" : "Click to lock"}
                      >
                        {fp.is_locked ? <Lock className="w-3 h-3 text-amber-600" /> : <Unlock className="w-3 h-3 text-slate-500" />}
                        <span>{fp.is_locked ? "LOCKED 🔒" : "UNLOCKED"}</span>
                      </button>
                    </td>

                    {/* Day & Period */}
                    <td className="p-4 font-mono font-bold text-slate-900">
                      <div>{fp.day}</div>
                      <div className="text-[11px] text-blue-600 font-semibold">Period {fp.period}</div>
                    </td>

                    {/* Activity Type */}
                    <td className="p-4">
                      <span className="px-2.5 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-700 font-medium">
                        {fp.activity_type}
                      </span>
                    </td>

                    {/* Class */}
                    <td className="p-4 font-medium text-indigo-600">
                      {fp.class_name || "All Classes (Institute-Wide)"}
                    </td>

                    {/* Faculty & Subject */}
                    <td className="p-4 text-slate-700">
                      <div className="font-semibold text-slate-900">{fp.subject_code ? `${fp.subject_code} - ${fp.subject_name}` : "—"}</div>
                      <div className="text-[11px] text-slate-500">{fp.faculty_name || "Unassigned"}</div>
                    </td>

                    {/* Room */}
                    <td className="p-4 font-mono text-slate-700">
                      {fp.room_number ? (
                        <span className="px-2 py-0.5 rounded bg-slate-100 border border-slate-200 font-bold">
                          {fp.room_number}
                        </span>
                      ) : "—"}
                    </td>

                    {/* Description */}
                    <td className="p-4 text-slate-500 max-w-[200px] truncate">
                      {fp.description || "—"}
                    </td>

                    {/* Actions */}
                    <td className="p-4 text-right space-x-2">
                      <button
                        onClick={() => handleDelete(fp.id)}
                        className="p-1.5 rounded-lg bg-red-50 hover:bg-red-100 border border-red-200 text-red-600 transition-colors"
                        title="Delete fixed period"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create / Edit Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Lock Timetable Period 🔒"
      >
        <form onSubmit={handleSave} className="space-y-4 text-xs">
          {errorMsg && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-600 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Day of Week *</label>
              <select
                value={formData.day}
                onChange={(e) => setFormData({ ...formData, day: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
                required
              >
                {days.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
            </div>

            <div>
              <label className="block text-slate-700 font-semibold mb-1">Period Number (1-8) *</label>
              <select
                value={formData.period}
                onChange={(e) => setFormData({ ...formData, period: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
                required
              >
                {periods.map(p => <option key={p} value={p}>Period {p}</option>)}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Activity Type *</label>
              <select
                value={formData.activity_type}
                onChange={(e) => setFormData({ ...formData, activity_type: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
                required
              >
                {activityTypes.map(a => <option key={a} value={a}>{a}</option>)}
              </select>
            </div>

            <div>
              <label className="block text-slate-700 font-semibold mb-1">Target Class (Optional)</label>
              <select
                value={formData.class_id}
                onChange={(e) => setFormData({ ...formData, class_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="">All Classes (Institute-wide)</option>
                {classes.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Subject (If Lab)</label>
              <select
                value={formData.subject_id}
                onChange={(e) => setFormData({ ...formData, subject_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="">None / Activity</option>
                {subjects.map(s => <option key={s.id} value={s.id}>{s.code} - {s.name}</option>)}
              </select>
            </div>

            <div>
              <label className="block text-slate-700 font-semibold mb-1">Faculty (Optional)</label>
              <select
                value={formData.faculty_id}
                onChange={(e) => setFormData({ ...formData, faculty_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="">None</option>
                {faculty.map(f => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>

            <div>
              <label className="block text-slate-700 font-semibold mb-1">Room (Optional)</label>
              <select
                value={formData.room_id}
                onChange={(e) => setFormData({ ...formData, room_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="">None</option>
                {rooms.map(r => <option key={r.id} value={r.id}>{r.room_number}</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Description / Notes</label>
            <input
              type="text"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="e.g., Fixed Data Structures Lab session for CSE-A"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-2 pt-2">
            <input
              type="checkbox"
              id="is_locked_chk"
              checked={formData.is_locked}
              onChange={(e) => setFormData({ ...formData, is_locked: e.target.checked })}
              className="w-4 h-4 rounded border-slate-300 text-amber-600 focus:ring-amber-500"
            />
            <label htmlFor="is_locked_chk" className="text-slate-700 font-semibold">
              🔒 Freeze this period (Strictly preserve during AI optimization)
            </label>
          </div>

          <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-100">
            <button
              type="button"
              onClick={() => setIsModalOpen(false)}
              className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-5 py-2 rounded-xl bg-amber-500 hover:bg-amber-600 text-slate-950 font-bold shadow-md shadow-amber-500/20"
            >
              Save & Lock Period 🔒
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

