import React, { useState, useEffect } from 'react';
import { 
  FileSpreadsheet, 
  Download, 
  Printer, 
  GraduationCap, 
  Users, 
  DoorOpen, 
  Calendar,
  FileText,
  CheckCircle2
} from 'lucide-react';
import { academicApi, exportApi } from '../services/api';

export const ReportsExportPage = () => {
  const [classes, setClasses] = useState([]);
  const [faculty, setFaculty] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [selectedClass, setSelectedClass] = useState('');
  const [selectedFaculty, setSelectedFaculty] = useState('');
  const [selectedRoom, setSelectedRoom] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [clsRes, facRes, rmRes] = await Promise.all([
          academicApi.getClasses(),
          academicApi.getFaculty(),
          academicApi.getRooms()
        ]);
        setClasses(clsRes.data);
        setFaculty(facRes.data);
        setRooms(rmRes.data);
      } catch (err) {
        console.error(err);
      }
    };
    fetchData();
  }, []);

  const [downloading, setDownloading] = useState(false);

  const handleTrigger = async (format, params, filename) => {
    try {
      setDownloading(true);
      await exportApi.triggerDownload(format, params, filename);
    } catch (err) {
      console.error("Export error:", err);
      alert("Download error: " + (err.response?.data?.detail || err.message));
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="space-y-6 animate-fade-in max-w-5xl mx-auto text-slate-800">
      {/* Header */}
      <div className="border-b border-slate-200 pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
          <FileSpreadsheet className="w-6 h-6 text-emerald-600" />
          <span>Publishing & Document Exports</span>
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Export publication-grade academic schedules in PDF and Excel (.xlsx) formats
        </p>
      </div>

      {/* Export Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* 1. Master Institutional Timetable */}
        <div className="bg-white rounded-2xl p-6 border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm">
          <div className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600">
              <Calendar className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Master Institutional Timetable</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Complete multi-department timetable including all theory, laboratory sessions, and locked fixed periods.
            </p>
          </div>

          <div className="flex items-center gap-3 pt-3 border-t border-slate-100">
            <button
              onClick={() => handleTrigger('pdf', {}, 'master_institutional_timetable')}
              className="flex-1 py-2.5 px-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-xs font-semibold text-rose-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-rose-600" />
              <span>Download PDF</span>
            </button>
            <button
              onClick={() => handleTrigger('excel', {}, 'master_institutional_timetable')}
              className="flex-1 py-2.5 px-3 rounded-xl bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 text-xs font-semibold text-emerald-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-emerald-600" />
              <span>Download Excel</span>
            </button>
          </div>
        </div>

        {/* 2. Class Section Timetable */}
        <div className="bg-white rounded-2xl p-6 border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm">
          <div className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-purple-50 border border-purple-100 flex items-center justify-center text-purple-600">
              <GraduationCap className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Class / Section Timetable</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Dedicated student schedule filtered for a specific class with batch laboratory slots and open electives.
            </p>
            <div>
              <select
                value={selectedClass}
                onChange={(e) => setSelectedClass(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900 focus:bg-white focus:border-purple-500 focus:outline-none mt-2 font-medium"
              >
                <option value="">Select Target Class (Optional)</option>
                {classes.map(c => <option key={c.id} value={c.id}>{c.name} ({c.department_code || 'CSE'})</option>)}
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-3 border-t border-slate-100">
            <button
              onClick={() => handleTrigger('pdf', { class_id: selectedClass }, `class_timetable_${selectedClass || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-xs font-semibold text-rose-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-rose-600" />
              <span>Download PDF</span>
            </button>
            <button
              onClick={() => handleTrigger('excel', { class_id: selectedClass }, `class_timetable_${selectedClass || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 text-xs font-semibold text-emerald-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-emerald-600" />
              <span>Download Excel</span>
            </button>
          </div>
        </div>

        {/* 3. Faculty Personal Timetable */}
        <div className="bg-white rounded-2xl p-6 border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm">
          <div className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600">
              <Users className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Faculty Individual Workload</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Personalized faculty teaching schedule highlighting classroom locations and lab commitments.
            </p>
            <div>
              <select
                value={selectedFaculty}
                onChange={(e) => setSelectedFaculty(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none mt-2 font-medium"
              >
                <option value="">Select Faculty Member (Optional)</option>
                {faculty.map(f => <option key={f.id} value={f.id}>{f.name} ({f.department_code})</option>)}
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-3 border-t border-slate-100">
            <button
              onClick={() => handleTrigger('pdf', { faculty_id: selectedFaculty }, `faculty_timetable_${selectedFaculty || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-xs font-semibold text-rose-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-rose-600" />
              <span>Download PDF</span>
            </button>
            <button
              onClick={() => handleTrigger('excel', { faculty_id: selectedFaculty }, `faculty_timetable_${selectedFaculty || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 text-xs font-semibold text-emerald-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-emerald-600" />
              <span>Download Excel</span>
            </button>
          </div>
        </div>

        {/* 4. Room & Lab Utilization Schedule */}
        <div className="bg-white rounded-2xl p-6 border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm">
          <div className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600">
              <DoorOpen className="w-5 h-5" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Room & Lab Facility Schedule</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Occupancy and booking schedule for specific lecture halls, computer labs, or seminar halls.
            </p>
            <div>
              <select
                value={selectedRoom}
                onChange={(e) => setSelectedRoom(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs text-slate-900 focus:bg-white focus:border-emerald-500 focus:outline-none mt-2 font-medium"
              >
                <option value="">Select Facility / Room (Optional)</option>
                {rooms.map(r => <option key={r.id} value={r.id}>{r.room_number} ({r.room_type})</option>)}
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-3 border-t border-slate-100">
            <button
              onClick={() => handleTrigger('pdf', { room_id: selectedRoom }, `room_timetable_${selectedRoom || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-xs font-semibold text-rose-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-rose-600" />
              <span>Download PDF</span>
            </button>
            <button
              onClick={() => handleTrigger('excel', { room_id: selectedRoom }, `room_timetable_${selectedRoom || 'all'}`)}
              className="flex-1 py-2.5 px-3 rounded-xl bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 text-xs font-semibold text-emerald-700 flex items-center justify-center gap-2 transition-all shadow-xs"
            >
              <Download className="w-3.5 h-3.5 text-emerald-600" />
              <span>Download Excel</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

