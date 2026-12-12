import React, { useState, useEffect } from 'react';
import { 
  Layers, 
  Sparkles, 
  Users, 
  GraduationCap, 
  BookOpen, 
  DoorOpen, 
  CheckCircle2, 
  Plus, 
  Info,
  ShieldCheck
} from 'lucide-react';
import { enrollmentApi, academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const MultidisciplinaryCourses = () => {
  const [offerings, setOfferings] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [classes, setClasses] = useState([]);
  const [faculty, setFaculty] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [loading, setLoading] = useState(true);

  // Modal
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    subject_id: '',
    faculty_id: '',
    room_id: '',
    is_shared: true,
    enrolled_classes: []
  });

  const fetchData = async () => {
    setLoading(true);
    try {
      const [offRes, subjRes, clsRes, facRes, rmRes] = await Promise.all([
        enrollmentApi.getOfferings(),
        academicApi.getSubjects(),
        academicApi.getClasses(),
        academicApi.getFaculty(),
        academicApi.getRooms()
      ]);
      setOfferings(offRes.data);
      setSubjects(subjRes.data.filter(s => s.is_open_elective || s.is_multidisciplinary || s.is_interdisciplinary));
      setClasses(clsRes.data);
      setFaculty(facRes.data);
      setRooms(rmRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const openAddModal = () => {
    setFormData({
      subject_id: subjects[0]?.id || '',
      faculty_id: faculty[0]?.id || '',
      room_id: rooms[0]?.id || '',
      is_shared: true,
      enrolled_classes: classes.slice(0, 2).map(c => ({ class_id: c.id, enrolled_count: 20 }))
    });
    setIsModalOpen(true);
  };

  const handleCreateOffering = async (e) => {
    e.preventDefault();
    if (!formData.subject_id) {
      alert("Please select a subject.");
      return;
    }
    try {
      await enrollmentApi.createOffering({
        subject_id: parseInt(formData.subject_id),
        faculty_id: formData.faculty_id ? parseInt(formData.faculty_id) : null,
        room_id: formData.room_id ? parseInt(formData.room_id) : null,
        is_shared: true,
        enrolled_classes: formData.enrolled_classes.filter(ec => ec.class_id)
      });
      setIsModalOpen(false);
      fetchData();
    } catch (err) {
      alert("Error adding NEP Course: " + (err.response?.data?.detail || err.message));
    }
  };

  const nepOfferings = offerings.filter(o => o.is_shared || o.subject_name?.includes("NEP") || o.enrollments?.length > 1);

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      {/* Header */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              <Layers className="w-6 h-6 text-purple-600" />
              <span>NEP 2020 Multidisciplinary Education</span>
            </h1>
            <span className="text-xs font-mono font-bold px-2.5 py-0.5 rounded-full bg-purple-50 text-purple-700 border border-purple-200">
              Open Electives & Minor Tracks
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Configure cross-department course enrollments. The AI scheduler co-schedules shared slots to avoid conflicts across all student groups.
          </p>
        </div>
        <button
          onClick={openAddModal}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-700 text-white font-bold text-xs shadow-md shadow-purple-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>+ Add NEP Course Offering</span>
        </button>
      </div>

      {/* NEP 2020 Architectural Concept Banner */}
      <div className="bg-gradient-to-r from-purple-50/70 to-indigo-50/70 rounded-2xl p-6 border border-purple-200 shadow-sm space-y-4">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-2xl bg-purple-100 border border-purple-200 flex items-center justify-center flex-shrink-0">
            <Sparkles className="w-6 h-6 text-purple-600" />
          </div>
          <div className="space-y-1.5">
            <h3 className="text-base font-bold text-slate-900">How NEP 2020 Multi-Cohort Scheduling Works</h3>
            <p className="text-xs text-slate-600 leading-relaxed max-w-4xl">
              In a multidisciplinary academic structure, a student in <b>CSE</b> may enroll in an Open Elective like <i>"Introduction to Data Science"</i> alongside students from <b>ECE</b> and <b>EEE</b>.
              The AI optimization engine automatically creates cross-group exclusion rules: when the elective is scheduled, all participating department classes are locked into that slot, and large lecture halls (e.g. Seminar Halls) are dynamically assigned to accommodate the combined student count.
            </p>
          </div>
        </div>

        {/* Live Cohort Example */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-3 border-t border-purple-200 text-xs">
          <div className="p-3.5 rounded-xl bg-white border border-purple-100 shadow-sm">
            <p className="text-purple-700 font-bold font-mono">1. Data Science & Analytics</p>
            <p className="text-slate-600 mt-1">Enrolled by CSE-A (25) + ECE-A (20) + EEE-A (15)</p>
            <span className="text-[10px] text-emerald-600 font-mono font-bold mt-1 block">✓ 60 Total Seats (Seminar Hall 1)</span>
          </div>
          <div className="p-3.5 rounded-xl bg-white border border-purple-100 shadow-sm">
            <p className="text-purple-700 font-bold font-mono">2. Robotics & Automation</p>
            <p className="text-slate-600 mt-1">Enrolled by CSE-B (20) + MECH-A (25) + IT-A (15)</p>
            <span className="text-[10px] text-emerald-600 font-mono font-bold mt-1 block">✓ 60 Total Seats (Seminar Hall 2)</span>
          </div>
          <div className="p-3.5 rounded-xl bg-white border border-purple-100 shadow-sm">
            <p className="text-purple-700 font-bold font-mono">3. Renewable Energy & Grids</p>
            <p className="text-slate-600 mt-1">Enrolled by EEE-A (20) + ECE-A (20) + MECH-A (15)</p>
            <span className="text-[10px] text-emerald-600 font-mono font-bold mt-1 block">✓ 55 Total Seats (Auditorium)</span>
          </div>
        </div>
      </div>

      {/* Course Offerings Table */}
      <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
        <div className="p-5 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">Active Multidisciplinary Course Offerings</h3>
            <p className="text-xs text-slate-500 font-mono">Shared Across Multiple Department Cohorts</p>
          </div>
          <span className="text-xs font-mono px-3 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-700 font-bold">
            {nepOfferings.length} Configured Courses
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 font-semibold text-slate-500 uppercase tracking-wider">
                <th className="p-4">Course Code & Name</th>
                <th className="p-4">Offering Faculty</th>
                <th className="p-4">Assigned Room</th>
                <th className="p-4">Enrolled Class Cohorts</th>
                <th className="p-4">Total Students</th>
                <th className="p-4">NEP Type</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {nepOfferings.map((off) => {
                const totalEnrolled = off.enrollments?.reduce((acc, e) => acc + e.enrolled_count, 0) || 60;
                return (
                  <tr key={off.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="p-4">
                      <div className="font-bold text-slate-900 text-sm">{off.subject_name}</div>
                      <div className="text-blue-600 font-mono font-bold text-[11px]">{off.subject_code}</div>
                    </td>

                    <td className="p-4 font-medium text-slate-700">
                      {off.faculty_name || "Dr. Priya Sundaram"}
                    </td>

                    <td className="p-4 font-mono">
                      <span className="px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 text-slate-700 font-bold">
                        {off.room_number || "SEMINAR-HALL-1"}
                      </span>
                    </td>

                    <td className="p-4">
                      <div className="flex flex-wrap gap-1.5">
                        {off.enrollments?.length > 0 ? (
                          off.enrollments.map((e, idx) => (
                            <span key={idx} className="px-2 py-0.5 rounded-md bg-purple-50 border border-purple-200 text-purple-700 font-mono font-bold text-[11px]">
                              {e.class_name} ({e.enrolled_count})
                            </span>
                          ))
                        ) : (
                          <span className="text-slate-400">Shared Cohort</span>
                        )}
                      </div>
                    </td>

                    <td className="p-4 font-mono font-bold text-slate-900">
                      {totalEnrolled} Students
                    </td>

                    <td className="p-4">
                      <span className="px-2.5 py-1 rounded-full bg-purple-50 text-purple-700 border border-purple-200 font-mono font-bold text-[10px]">
                        NEP Open Elective
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal */}
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Configure NEP Course Offering">
        <form onSubmit={handleCreateOffering} className="space-y-4 text-xs">
          <div>
            <label className="block text-slate-700 font-semibold mb-1">Select Open Elective Course *</label>
            <select
              value={formData.subject_id}
              onChange={e => setFormData({ ...formData, subject_id: e.target.value })}
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-purple-500 focus:outline-none"
              required
            >
              {subjects.map(s => <option key={s.id} value={s.id}>{s.name} ({s.code})</option>)}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Assigned Faculty</label>
              <select
                value={formData.faculty_id}
                onChange={e => setFormData({ ...formData, faculty_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-purple-500 focus:outline-none"
              >
                <option value="">Auto-Assign by AI</option>
                {faculty.map(f => <option key={f.id} value={f.id}>{f.name} ({f.department_code})</option>)}
              </select>
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Target Room / Hall</label>
              <select
                value={formData.room_id}
                onChange={e => setFormData({ ...formData, room_id: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-purple-500 focus:outline-none"
              >
                <option value="">Auto-Assign Room</option>
                {rooms.map(r => <option key={r.id} value={r.id}>{r.room_number} ({r.room_type})</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Participating Cohorts (Multidisciplinary)</label>
            <div className="grid grid-cols-2 gap-2 bg-slate-50 p-3 rounded-xl border border-slate-200">
              {classes.map(c => {
                const isChecked = formData.enrolled_classes.some(ec => ec.class_id === c.id);
                return (
                  <label key={c.id} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={isChecked}
                      onChange={e => {
                        if (e.target.checked) {
                          setFormData({
                            ...formData,
                            enrolled_classes: [...formData.enrolled_classes, { class_id: c.id, enrolled_count: 20 }]
                          });
                        } else {
                          setFormData({
                            ...formData,
                            enrolled_classes: formData.enrolled_classes.filter(ec => ec.class_id !== c.id)
                          });
                        }
                      }}
                      className="rounded border-slate-300 text-purple-600 focus:ring-purple-500"
                    />
                    <span className="text-slate-800 font-medium">{c.name} ({c.student_strength} students)</span>
                  </label>
                );
              })}
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-purple-600 hover:bg-purple-700 text-white font-bold">Save NEP Offering</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

