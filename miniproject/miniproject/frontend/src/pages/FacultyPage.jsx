import React, { useState, useEffect } from 'react';
import { Users, Plus, Mail, Building2, Clock, Sparkles, UserCheck } from 'lucide-react';
import { academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const FacultyPage = () => {
  const [facultyList, setFacultyList] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [subjectList, setSubjectList] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    faculty_id: '',
    name: '',
    email: '',
    department_id: '',
    subject_id: '',
    designation: 'Assistant Professor',
    max_periods_per_day: 4,
    max_periods_per_week: 18,
    preferred_periods: '1,2,3'
  });

  const fetchData = async () => {
    try {
      const [facRes, deptRes, subjRes] = await Promise.all([
        academicApi.getFaculty(),
        academicApi.getDepartments(),
        academicApi.getSubjects()
      ]);
      setFacultyList(facRes.data);
      setDepartments(deptRes.data);
      setSubjectList(subjRes.data);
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
    const defaultDept = departments[0];
    const nextNum = facultyList.length + 1;
    const defaultCode = defaultDept?.code || 'CSE';
    setFormData({
      faculty_id: `FAC-${defaultCode}-${String(nextNum).padStart(3, '0')}`,
      name: '',
      email: '',
      department_id: defaultDept?.id || '',
      subject_id: subjectList[0]?.id || '',
      designation: 'Assistant Professor',
      max_periods_per_day: 4,
      max_periods_per_week: 18,
      preferred_periods: '1,2,3'
    });
    setIsModalOpen(true);
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    const deptId = parseInt(formData.department_id) || departments[0]?.id;
    if (!deptId) {
      alert("Please ensure at least one department exists before adding faculty.");
      return;
    }
    const deptCode = departments.find(d => d.id === deptId)?.code || 'FAC';
    const finalFacId = formData.faculty_id.trim() || `FAC-${deptCode}-${Math.floor(100 + Math.random() * 900)}`;
    const finalEmail = formData.email.trim();
    const subId = formData.subject_id ? parseInt(formData.subject_id) : null;

    try {
      await academicApi.createFaculty({
        ...formData,
        faculty_id: finalFacId,
        name: formData.name.trim(),
        email: finalEmail,
        department_id: deptId,
        assigned_subject_ids: subId ? [subId] : [],
        max_periods_per_day: parseInt(formData.max_periods_per_day) || 4,
        max_periods_per_week: parseInt(formData.max_periods_per_week) || 18
      });
      setIsModalOpen(false);
      fetchData();
    } catch (err) {
      alert("Error adding faculty: " + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <Users className="w-6 h-6 text-blue-600" />
            <span>Faculty Directory</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">Faculty profiles, workloads, and teaching allocations ({facultyList.length} total)</p>
        </div>
        <button
          onClick={openAddModal}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>+ Add Faculty</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {facultyList.map(f => (
          <div key={f.id} className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4 hover:shadow-md transition-all">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                  {f.faculty_id}
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-1.5">{f.name}</h3>
                <p className="text-xs text-indigo-600 font-medium">{f.designation}</p>
                {f.assigned_subject_names?.length > 0 && (
                  <p className="text-xs text-emerald-600 font-medium mt-1">📚 {f.assigned_subject_names.join(', ')}</p>
                )}
              </div>
              <span className="px-2.5 py-1 rounded-full bg-slate-100 border border-slate-200 text-[10px] font-mono font-bold text-slate-600">
                {f.department_code}
              </span>
            </div>

            <div className="space-y-1.5 text-xs text-slate-600">
              <div className="flex items-center gap-2">
                <Mail className="w-3.5 h-3.5 text-slate-400" />
                <span className="truncate">{f.email}</span>
              </div>
              <div className="flex items-center gap-2">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                <span>Max: {f.max_periods_per_day}/day • {f.max_periods_per_week}/week</span>
              </div>
            </div>

            {f.preferred_periods && (
              <div className="pt-3 border-t border-slate-100 text-[11px] font-mono text-slate-500">
                Preferred Slots: <span className="text-amber-600 font-semibold">Periods {f.preferred_periods} ⭐</span>
              </div>
            )}
          </div>
        ))}
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Add Faculty Member">
        <form onSubmit={handleCreate} className="space-y-4 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Faculty ID *</label>
              <input
                type="text"
                required
                value={formData.faculty_id}
                onChange={e => setFormData({ ...formData, faculty_id: e.target.value })}
                placeholder="e.g. FAC-CSE-011"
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
            <label className="block text-slate-700 font-semibold mb-1">Full Name *</label>
            <input
              type="text"
              required
              value={formData.name}
              onChange={e => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g. Dr. K. Venkataraman"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Email Address *</label>
            <input
              type="email"
              required
              value={formData.email}
              onChange={e => setFormData({ ...formData, email: e.target.value })}
              placeholder="e.g. venkat@nitas.ac.in"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Designation</label>
              <select
                value={formData.designation}
                onChange={e => setFormData({ ...formData, designation: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="Professor">Professor</option>
                <option value="Associate Professor">Associate Professor</option>
                <option value="Assistant Professor">Assistant Professor</option>
                <option value="Guest Lecturer">Guest Lecturer</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Teaching Subject / Course</label>
              <select
                value={formData.subject_id}
                onChange={e => setFormData({ ...formData, subject_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="">-- Select Subject / Unassigned --</option>
                {subjectList.map(s => (
                  <option key={s.id} value={s.id}>{s.name} ({s.code})</option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Max Classes / Day</label>
              <input
                type="number"
                min="1"
                max="8"
                value={formData.max_periods_per_day}
                onChange={e => setFormData({ ...formData, max_periods_per_day: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Max Classes / Week</label>
              <input
                type="number"
                min="1"
                max="30"
                value={formData.max_periods_per_week}
                onChange={e => setFormData({ ...formData, max_periods_per_week: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold">Add Faculty</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

