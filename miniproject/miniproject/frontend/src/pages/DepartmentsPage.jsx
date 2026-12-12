import React, { useState, useEffect } from 'react';
import { Building2, Plus, Users, BookOpen, GraduationCap } from 'lucide-react';
import { academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const DepartmentsPage = () => {
  const [departments, setDepartments] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({ code: '', name: '', description: '', head_of_department: '' });

  const fetchData = async () => {
    try {
      const res = await academicApi.getDepartments();
      setDepartments(res.data);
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
      await academicApi.createDepartment(formData);
      setIsModalOpen(false);
      setFormData({ code: '', name: '', description: '', head_of_department: '' });
      fetchData();
    } catch (err) {
      alert("Error: " + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      <div className="flex items-center justify-between border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            <Building2 className="w-6 h-6 text-blue-600" />
            <span>Academic Departments</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">Configure and manage academic departments and branches</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-600/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Add Department</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {departments.map(d => (
          <div key={d.id} className="bg-white rounded-2xl p-6 border border-slate-200 space-y-3 hover:border-blue-300 hover:shadow-md transition-all shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold px-2.5 py-1 rounded-lg bg-blue-50 text-blue-700 border border-blue-200">
                {d.code}
              </span>
              <span className="text-xs text-slate-500 font-mono">HOD: {d.head_of_department || '—'}</span>
            </div>
            <h3 className="text-base font-bold text-slate-900">{d.name}</h3>
            <p className="text-xs text-slate-500 line-clamp-2">{d.description || 'Engineering department'}</p>
            
            <div className="grid grid-cols-3 gap-2 pt-3 border-t border-slate-100 text-xs font-mono text-slate-700">
              <div className="text-center p-2 rounded-lg bg-slate-50 border border-slate-100">
                <span className="text-[10px] text-slate-400 block">FACULTY</span>
                <span className="font-bold text-slate-900">{d.faculty_count}</span>
              </div>
              <div className="text-center p-2 rounded-lg bg-slate-50 border border-slate-100">
                <span className="text-[10px] text-slate-400 block">CLASSES</span>
                <span className="font-bold text-slate-900">{d.classes_count}</span>
              </div>
              <div className="text-center p-2 rounded-lg bg-slate-50 border border-slate-100">
                <span className="text-[10px] text-slate-400 block">SUBJECTS</span>
                <span className="font-bold text-slate-900">{d.subjects_count}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Create New Department">
        <form onSubmit={handleCreate} className="space-y-4 text-xs text-slate-800">
          <div>
            <label className="block text-slate-700 mb-1 font-semibold">Department Code *</label>
            <input
              type="text"
              required
              value={formData.code}
              onChange={e => setFormData({ ...formData, code: e.target.value })}
              placeholder="e.g. AI-DS"
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-slate-700 mb-1 font-semibold">Department Name *</label>
            <input
              type="text"
              required
              value={formData.name}
              onChange={e => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g. Artificial Intelligence and Data Science"
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-slate-700 mb-1 font-semibold">Head of Department</label>
            <input
              type="text"
              value={formData.head_of_department}
              onChange={e => setFormData({ ...formData, head_of_department: e.target.value })}
              placeholder="e.g. Dr. S. Ramanujan"
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-slate-700 mb-1 font-semibold">Description</label>
            <textarea
              value={formData.description}
              onChange={e => setFormData({ ...formData, description: e.target.value })}
              rows="3"
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            ></textarea>
          </div>
          <div className="flex justify-end gap-3 pt-3 border-t border-slate-200">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold shadow-md shadow-blue-600/20">Create Department</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

