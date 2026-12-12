import React, { useState, useEffect } from 'react';
import { BookOpen, Plus, FlaskConical, Layers, Sparkles } from 'lucide-react';
import { academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const SubjectsPage = () => {
  const [subjects, setSubjects] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [facultyList, setFacultyList] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    code: '',
    name: '',
    department_id: '',
    faculty_id: '',
    subject_type: 'Core',
    credits: 3,
    hours_per_week: 3,
    is_lab: false,
    consecutive_periods: 1,
    required_room_type: 'Classroom',
    requires_batch_split: false,
    is_open_elective: false
  });

  const fetchData = async () => {
    try {
      const [subjRes, deptRes, facRes] = await Promise.all([
        academicApi.getSubjects(),
        academicApi.getDepartments(),
        academicApi.getFaculty()
      ]);
      setSubjects(subjRes.data);
      setDepartments(deptRes.data);
      setFacultyList(facRes.data);
      if (deptRes.data.length > 0 && !formData.department_id) {
        setFormData(prev => ({ ...prev, department_id: deptRes.data[0].id }));
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const openAddModal = () => {
    setFormData({
      code: '',
      name: '',
      department_id: departments[0]?.id || '',
      faculty_id: facultyList[0]?.id || '',
      subject_type: 'Core',
      credits: 3,
      hours_per_week: 3,
      is_lab: false,
      consecutive_periods: 1,
      required_room_type: 'Classroom',
      requires_batch_split: false,
      is_open_elective: false
    });
    setIsModalOpen(true);
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    const deptId = parseInt(formData.department_id) || departments[0]?.id;
    if (!deptId) {
      alert("Please ensure a department exists before adding courses.");
      return;
    }
    const facId = formData.faculty_id ? parseInt(formData.faculty_id) : null;
    try {
      await academicApi.createSubject({
        ...formData,
        code: formData.code.trim().toUpperCase(),
        name: formData.name.trim(),
        department_id: deptId,
        assigned_faculty_ids: facId ? [facId] : [],
        credits: parseInt(formData.credits) || 3,
        hours_per_week: parseInt(formData.hours_per_week) || 3,
        consecutive_periods: formData.is_lab ? 2 : (parseInt(formData.consecutive_periods) || 1)
      });
      setIsModalOpen(false);
      fetchData();
    } catch (err) {
      alert("Error creating course: " + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-blue-600" />
            <span>Courses & Curriculum</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">Core theory courses, 2-hour labs, and NEP 2020 open electives ({subjects.length} total)</p>
        </div>
        <button
          onClick={openAddModal}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>+ Add Course</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {subjects.map(s => (
          <div key={s.id} className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4 hover:shadow-md transition-all">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                  {s.code}
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-1.5">{s.name}</h3>
                <p className="text-xs text-slate-500">{s.department_name}</p>
                {s.assigned_faculty_names?.length > 0 && (
                  <p className="text-xs text-blue-600 font-medium mt-1">👤 {s.assigned_faculty_names.join(', ')}</p>
                )}
              </div>
              <div className="flex flex-col items-end gap-1">
                {s.is_open_elective && (
                  <span className="px-2 py-0.5 rounded bg-purple-50 text-purple-700 border border-purple-200 text-[10px] font-mono font-bold">
                    NEP Elective
                  </span>
                )}
                {s.is_lab && (
                  <span className="px-2 py-0.5 rounded bg-sky-50 text-sky-700 border border-sky-200 text-[10px] font-mono font-bold">
                    🧪 Lab Block
                  </span>
                )}
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 pt-3 border-t border-slate-100 text-xs font-mono text-slate-700">
              <div className="p-2 rounded-xl bg-slate-50 border border-slate-100 text-center">
                <span className="text-[10px] text-slate-400 block font-sans">HOURS/WK</span>
                <span className="font-bold text-blue-600">{s.hours_per_week}h</span>
              </div>
              <div className="p-2 rounded-xl bg-slate-50 border border-slate-100 text-center">
                <span className="text-[10px] text-slate-400 block font-sans">CREDITS</span>
                <span className="font-bold text-slate-900">{s.credits}</span>
              </div>
              <div className="p-2 rounded-xl bg-slate-50 border border-slate-100 text-center">
                <span className="text-[10px] text-slate-400 block font-sans">ROOM TYPE</span>
                <span className="font-bold text-indigo-600 truncate block">{s.required_room_type}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Create New Course">
        <form onSubmit={handleCreate} className="space-y-4 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Course Code / ID *</label>
              <input
                type="text"
                required
                value={formData.code}
                onChange={e => setFormData({ ...formData, code: e.target.value })}
                placeholder="e.g. CS601"
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Department *</label>
              <select
                value={formData.department_id}
                onChange={e => setFormData({ ...formData, department_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
                required
              >
                {departments.map(d => <option key={d.id} value={d.id}>{d.name} ({d.code})</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Course Name *</label>
            <input
              type="text"
              required
              value={formData.name}
              onChange={e => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g. Machine Learning & Neural Networks"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Course Taking Faculty (Instructor)</label>
            <select
              value={formData.faculty_id}
              onChange={e => setFormData({ ...formData, faculty_id: e.target.value })}
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            >
              <option value="">-- Select Faculty / Auto Assign --</option>
              {facultyList.map(f => (
                <option key={f.id} value={f.id}>{f.name} ({f.department_code || 'Faculty'})</option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Hours / Week</label>
              <input
                type="number"
                min="1"
                max="10"
                value={formData.hours_per_week}
                onChange={e => setFormData({ ...formData, hours_per_week: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Credits</label>
              <input
                type="number"
                min="1"
                max="8"
                value={formData.credits}
                onChange={e => setFormData({ ...formData, credits: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Room Type</label>
              <select
                value={formData.required_room_type}
                onChange={e => setFormData({ ...formData, required_room_type: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="Classroom">Classroom</option>
                <option value="Computer Lab">Computer Lab</option>
                <option value="Electronics Lab">Electronics Lab</option>
                <option value="Mechanical Lab">Mechanical Lab</option>
                <option value="Seminar Hall">Seminar Hall</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 pt-2">
            <label className="flex items-center gap-2 text-slate-700 font-medium cursor-pointer">
              <input
                type="checkbox"
                checked={formData.is_lab}
                onChange={e => setFormData({ ...formData, is_lab: e.target.checked, consecutive_periods: e.target.checked ? 2 : 1 })}
                className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
              />
              <span>🧪 Laboratory (2 Periods)</span>
            </label>
            <label className="flex items-center gap-2 text-slate-700 font-medium cursor-pointer">
              <input
                type="checkbox"
                checked={formData.is_open_elective}
                onChange={e => setFormData({ ...formData, is_open_elective: e.target.checked, is_multidisciplinary: e.target.checked })}
                className="rounded border-slate-300 text-purple-600 focus:ring-purple-500"
              />
              <span>🌟 NEP Open Elective</span>
            </label>
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold">Create Course</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

