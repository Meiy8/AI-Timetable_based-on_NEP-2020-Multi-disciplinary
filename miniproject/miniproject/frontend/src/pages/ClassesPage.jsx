import React, { useState, useEffect } from 'react';
import { GraduationCap, Plus, Users, Building2 } from 'lucide-react';
import { academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const ClassesPage = () => {
  const [classes, setClasses] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    department_id: '',
    name: '',
    year: 3,
    semester: 5,
    section: 'A',
    student_strength: 60
  });

  const fetchData = async () => {
    try {
      const [clsRes, deptRes] = await Promise.all([
        academicApi.getClasses(),
        academicApi.getDepartments()
      ]);
      setClasses(clsRes.data);
      setDepartments(deptRes.data);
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

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await academicApi.createClass({
        ...formData,
        department_id: parseInt(formData.department_id),
        year: parseInt(formData.year),
        semester: parseInt(formData.semester),
        student_strength: parseInt(formData.student_strength)
      });
      setIsModalOpen(false);
      fetchData();
    } catch (err) {
      alert("Error: " + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <GraduationCap className="w-6 h-6 text-blue-600" />
            <span>Classes & Student Cohorts</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">Class sections and laboratory student batches</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Add Class Section</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {classes.map(c => (
          <div key={c.id} className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4 hover:shadow-md transition-all">
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold font-mono px-3 py-1 rounded-lg bg-blue-50 text-blue-700 border border-blue-200">
                {c.name}
              </span>
              <span className="text-xs text-slate-500 font-mono font-medium">Year {c.year} • Sem {c.semester}</span>
            </div>
            <div>
              <p className="text-xs text-slate-500">{c.department_name}</p>
              <h4 className="text-base font-bold text-slate-900 mt-0.5">Strength: {c.student_strength} Students</h4>
            </div>

            <div className="pt-3 border-t border-slate-100 space-y-1.5 text-xs">
              <p className="text-slate-400 text-[11px] uppercase tracking-wider font-semibold">Lab Batches:</p>
              <div className="flex flex-wrap gap-2">
                {c.student_groups?.map((g, idx) => (
                  <span key={idx} className="px-2.5 py-1 rounded-lg bg-slate-50 border border-slate-200 text-slate-700 font-mono text-[11px] font-medium">
                    {g.name} ({g.student_count} pax)
                  </span>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Add Class Section">
        <form onSubmit={handleCreate} className="space-y-4 text-xs">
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
          <div>
            <label className="block text-slate-700 font-semibold mb-1">Class Section Name *</label>
            <input
              type="text"
              required
              value={formData.name}
              onChange={e => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g. CSE-C"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Year</label>
              <input
                type="number"
                value={formData.year}
                onChange={e => setFormData({ ...formData, year: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Semester</label>
              <input
                type="number"
                value={formData.semester}
                onChange={e => setFormData({ ...formData, semester: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Student Strength</label>
              <input
                type="number"
                value={formData.student_strength}
                onChange={e => setFormData({ ...formData, student_strength: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
          </div>
          <div className="flex justify-end gap-3 pt-3">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold">Add Class</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

