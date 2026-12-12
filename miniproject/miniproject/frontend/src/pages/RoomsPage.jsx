import React, { useState, useEffect } from 'react';
import { DoorOpen, Plus, Users, Cpu, Layers } from 'lucide-react';
import { academicApi } from '../services/api';
import { Modal } from '../components/common/Modal';

export const RoomsPage = () => {
  const [rooms, setRooms] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    room_number: '',
    building: 'Main Academic Block',
    floor: 1,
    room_type: 'Classroom',
    capacity: 60,
    equipment: 'Projector, Audio System'
  });

  const fetchData = async () => {
    try {
      const res = await academicApi.getRooms();
      setRooms(res.data);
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
      await academicApi.createRoom({
        ...formData,
        floor: parseInt(formData.floor),
        capacity: parseInt(formData.capacity)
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
            <DoorOpen className="w-6 h-6 text-blue-600" />
            <span>Rooms & Laboratories</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">Classrooms, computer labs, electronics labs, and seminar halls ({rooms.length} total)</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-500/20 transition-all"
        >
          <Plus className="w-4 h-4" />
          <span>Add Room</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {rooms.map(r => (
          <div key={r.id} className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3 hover:shadow-md transition-all">
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold font-mono px-3 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200">
                {r.room_number}
              </span>
              <span className="text-[11px] font-mono text-slate-400">Floor {r.floor}</span>
            </div>
            <div>
              <h4 className="text-sm font-bold text-slate-900">{r.room_type}</h4>
              <p className="text-xs text-slate-500 truncate">{r.building}</p>
            </div>

            <div className="pt-2 border-t border-slate-100 text-xs font-mono flex items-center justify-between text-slate-600">
              <span className="text-slate-400">Capacity:</span>
              <span className="font-bold text-emerald-600">{r.capacity} Seats</span>
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Add Academic Room / Lab">
        <form onSubmit={handleCreate} className="space-y-4 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Room Number *</label>
              <input
                type="text"
                required
                value={formData.room_number}
                onChange={e => setFormData({ ...formData, room_number: e.target.value })}
                placeholder="e.g. C-401"
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Room Type *</label>
              <select
                value={formData.room_type}
                onChange={e => setFormData({ ...formData, room_type: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              >
                <option value="Classroom">Classroom</option>
                <option value="Computer Lab">Computer Lab</option>
                <option value="Electronics Lab">Electronics Lab</option>
                <option value="Mechanical Lab">Mechanical Lab</option>
                <option value="Seminar Hall">Seminar Hall</option>
                <option value="Auditorium">Auditorium</option>
                <option value="Library">Library</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Building</label>
              <input
                type="text"
                value={formData.building}
                onChange={e => setFormData({ ...formData, building: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-slate-700 font-semibold mb-1">Capacity (Seats)</label>
              <input
                type="number"
                value={formData.capacity}
                onChange={e => setFormData({ ...formData, capacity: e.target.value })}
                className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Equipment / Facilities</label>
            <input
              type="text"
              value={formData.equipment}
              onChange={e => setFormData({ ...formData, equipment: e.target.value })}
              placeholder="e.g. Projector, 40 High-End Workstations"
              className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-3 pt-3">
            <button type="button" onClick={() => setIsModalOpen(false)} className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium">Cancel</button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold">Add Room</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

