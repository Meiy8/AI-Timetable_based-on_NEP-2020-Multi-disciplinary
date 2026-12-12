import React, { useState, useEffect, useMemo } from 'react';
import { 
  Calendar, 
  Download, 
  Printer, 
  Filter, 
  Building2, 
  Users, 
  GraduationCap, 
  DoorOpen, 
  ChevronDown,
  Layers,
  Sparkles,
  Coffee,
  CheckCircle2,
  Clock
} from 'lucide-react';
import { timetableApi, academicApi, exportApi } from '../services/api';
import { useAuth } from '../context/AuthContext';

export const TimetableView = () => {
  const { activeRole } = useAuth();
  const [activeTab, setActiveTab] = useState('full'); // 'full' | 'department' | 'faculty' | 'student'
  const [selectedDept, setSelectedDept] = useState('');
  const [selectedWeek, setSelectedWeek] = useState('Week 1 (22 - 26 Sep 2026)');
  const [selectedClass, setSelectedClass] = useState('');
  const [selectedFaculty, setSelectedFaculty] = useState('');
  const [selectedRoom, setSelectedRoom] = useState('');
  
  const [departments, setDepartments] = useState([]);
  const [classes, setClasses] = useState([]);
  const [faculty, setFaculty] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);

  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
  
  const timeSlots = [
    { period: 1, time: "09:00 - 10:00" },
    { period: 2, time: "10:00 - 11:00" },
    { period: 3, time: "11:00 - 12:00" },
    { period: "lunch", time: "12:00 - 01:00", isLunch: true },
    { period: 5, time: "02:00 - 03:00" },
    { period: 6, time: "03:00 - 04:00" },
    { period: 7, time: "04:00 - 05:00" },
  ];

  // Subject palette colors matching the screenshot
  const getSubjectColorStyles = (subjectCode, isLab, isElective) => {
    if (isLab) {
      return {
        bg: "bg-[#e0f2fe] text-[#0369a1] border-[#bae6fd]", // Light cyan/blue lab
        badge: "bg-[#0284c7] text-white"
      };
    }
    if (subjectCode?.startsWith('CS101') || subjectCode?.includes('Data Structures')) {
      return {
        bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]", // Light pastel green
        badge: "bg-[#16a34a] text-white"
      };
    }
    if (subjectCode?.startsWith('MA101') || subjectCode?.includes('Mathematics')) {
      return {
        bg: "bg-[#e0e7ff] text-[#4338ca] border-[#c7d2fe]", // Light pastel indigo/blue
        badge: "bg-[#4f46e5] text-white"
      };
    }
    if (subjectCode?.startsWith('CS102') || subjectCode?.includes('Networks')) {
      return {
        bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]", // Sky blue
        badge: "bg-[#0284c7] text-white"
      };
    }
    if (subjectCode?.startsWith('PH101') || subjectCode?.startsWith('ECON101') || subjectCode?.includes('Economics')) {
      return {
        bg: "bg-[#f3e8ff] text-[#7e22ce] border-[#e9d5ff]", // Light pastel purple
        badge: "bg-[#9333ea] text-white"
      };
    }
    if (subjectCode?.includes('AI') || subjectCode?.includes('Intelligence')) {
      return {
        bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]", // Peach/orange
        badge: "bg-[#ea580c] text-white"
      };
    }
    if (subjectCode?.startsWith('HS101') || subjectCode?.includes('Communication')) {
      return {
        bg: "bg-[#fef9c3] text-[#a16207] border-[#fef08a]", // Soft yellow
        badge: "bg-[#ca8a04] text-white"
      };
    }

    // Default pleasant pastel
    return {
      bg: "bg-[#f1f5f9] text-[#334155] border-[#e2e8f0]",
      badge: "bg-[#475569] text-white"
    };
  };

  const fetchDropdowns = async () => {
    try {
      const [deptRes, clsRes, facRes, rmRes] = await Promise.all([
        academicApi.getDepartments(),
        academicApi.getClasses(),
        academicApi.getFaculty(),
        academicApi.getRooms()
      ]);
      setDepartments(deptRes.data || []);
      setClasses(clsRes.data || []);
      setFaculty(facRes.data || []);
      setRooms(rmRes.data || []);
      if (clsRes.data && clsRes.data.length > 0 && !selectedClass) {
        setSelectedClass(clsRes.data[0].id.toString());
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchTimetable = async () => {
    setLoading(true);
    try {
      const params = {};
      if (selectedDept) params.department_id = selectedDept;
      if (activeTab === 'student' && selectedClass) params.class_id = selectedClass;
      if (activeTab === 'faculty' && selectedFaculty) params.faculty_id = selectedFaculty;
      if (selectedRoom) params.room_id = selectedRoom;

      const res = await timetableApi.getTimetable(params);
      setEntries(res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDropdowns();
  }, []);

  useEffect(() => {
    fetchTimetable();
  }, [selectedDept, selectedClass, selectedFaculty, selectedRoom, activeTab]);

  // Build grid map: [day][period] -> entry
  const gridMatrix = useMemo(() => {
    const matrix = {};
    days.forEach(d => {
      matrix[d] = {};
    });
    entries.forEach(e => {
      if (matrix[e.day]) {
        matrix[e.day][e.period] = e;
      }
    });
    return matrix;
  }, [entries]);

  return (
    <div className="space-y-5 animate-fade-in text-slate-800">
      
      {/* Top Header: Title & Dropdown Filters */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            College Timetable
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Academic Schedule Matrix • NEP 2020 Aligned
          </p>
        </div>

        {/* Right Dropdowns: Departments & Week */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Department Filter */}
          <div className="relative">
            <select
              value={selectedDept}
              onChange={(e) => setSelectedDept(e.target.value)}
              className="bg-white border border-slate-300 text-slate-700 text-xs rounded-xl pl-3 pr-8 py-2 focus:border-blue-500 focus:outline-none appearance-none font-medium cursor-pointer shadow-sm"
            >
              <option value="">All Departments</option>
              {departments.map(d => (
                <option key={d.id} value={d.id}>{d.name} ({d.code})</option>
              ))}
            </select>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2.5 top-2.5 pointer-events-none" />
          </div>

          {/* Week Filter */}
          <div className="relative">
            <select
              value={selectedWeek}
              onChange={(e) => setSelectedWeek(e.target.value)}
              className="bg-white border border-slate-300 text-slate-700 text-xs rounded-xl pl-3 pr-8 py-2 focus:border-blue-500 focus:outline-none appearance-none font-medium cursor-pointer shadow-sm"
            >
              <option value="Week 1 (22 - 26 Sep 2026)">Week 1 (22 - 26 Sep 2026)</option>
              <option value="Week 2 (29 Sep - 03 Oct 2026)">Week 2 (29 Sep - 03 Oct 2026)</option>
              <option value="Week 3 (06 - 10 Oct 2026)">Week 3 (06 - 10 Oct 2026)</option>
            </select>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2.5 top-2.5 pointer-events-none" />
          </div>

          {/* PDF & Print Export */}
          <a
            href={exportApi.downloadPdfUrl({ department_id: selectedDept, class_id: selectedClass })}
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm transition-all"
          >
            <Download className="w-3.5 h-3.5" />
            <span>PDF</span>
          </a>

          <button
            onClick={() => window.print()}
            className="p-2 rounded-xl bg-white hover:bg-slate-50 text-slate-600 hover:text-slate-900 border border-slate-200 shadow-sm transition-all"
            title="Print Schedule"
          >
            <Printer className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Secondary Tab Navigation Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-2">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveTab('full')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activeTab === 'full'
                ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            Full Timetable
          </button>

          <button
            onClick={() => setActiveTab('department')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activeTab === 'department'
                ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            Department Wise
          </button>

          <button
            onClick={() => setActiveTab('faculty')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activeTab === 'faculty'
                ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            Faculty Wise
          </button>

          <button
            onClick={() => setActiveTab('student')}
            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activeTab === 'student'
                ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            Student Wise
          </button>
        </div>

        {/* Dynamic Context Selector based on Tab */}
        {activeTab === 'faculty' && (
          <div className="flex items-center gap-2 text-xs">
            <span className="text-slate-500 font-medium">Select Faculty:</span>
            <select
              value={selectedFaculty}
              onChange={(e) => setSelectedFaculty(e.target.value)}
              className="bg-white border border-slate-300 text-slate-700 text-xs rounded-lg px-2.5 py-1.5 focus:border-blue-500 focus:outline-none shadow-sm"
            >
              <option value="">All Faculty</option>
              {faculty.map(f => (
                <option key={f.id} value={f.id}>{f.name} ({f.department_code})</option>
              ))}
            </select>
          </div>
        )}

        {activeTab === 'student' && (
          <div className="flex items-center gap-2 text-xs">
            <span className="text-slate-500 font-medium">Select Section / Class:</span>
            <select
              value={selectedClass}
              onChange={(e) => setSelectedClass(e.target.value)}
              className="bg-white border border-slate-300 text-slate-700 text-xs rounded-lg px-2.5 py-1.5 focus:border-blue-500 focus:outline-none shadow-sm"
            >
              <option value="">All Sections</option>
              {classes.map(c => (
                <option key={c.id} value={c.id}>{c.name} ({c.department_code})</option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Main Timetable Grid with Pastel Color-Coded Cards */}
      <div className="bg-white rounded-2xl border border-slate-200/90 overflow-hidden shadow-sm text-slate-800">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-center min-w-[850px]">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-600">
                <th className="py-3.5 px-4 w-32 border-r border-slate-200 font-semibold text-slate-700">Time</th>
                {days.map(day => (
                  <th key={day} className="py-3.5 px-3 border-r border-slate-200 last:border-r-0 font-bold text-slate-800">
                    {day}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 text-xs">
              {timeSlots.map((slot, sIdx) => {
                if (slot.isLunch) {
                  return (
                    <tr key="lunch" className="bg-slate-100/70 font-medium text-slate-500">
                      <td className="py-2.5 px-3 border-r border-slate-200 font-mono text-[11px] font-semibold text-slate-600 bg-slate-50">
                        {slot.time}
                      </td>
                      <td colSpan={days.length} className="py-2.5 px-3 text-center tracking-wider text-slate-500 font-semibold italic">
                        Lunch Break
                      </td>
                    </tr>
                  );
                }

                const periodNum = slot.period;

                return (
                  <tr key={periodNum} className="hover:bg-slate-50/60 transition-colors">
                    <td className="py-3 px-3 border-r border-slate-200 font-mono text-[11px] font-semibold text-slate-600 bg-slate-50">
                      {slot.time}
                    </td>

                    {days.map(day => {
                      const entry = gridMatrix[day]?.[periodNum];

                      if (!entry) {
                        return (
                          <td key={day} className="py-3 px-2 border-r border-slate-200 last:border-r-0 text-slate-400 font-medium">
                            <div className="h-16 flex items-center justify-center text-[11px] text-slate-400">
                              Free
                            </div>
                          </td>
                        );
                      }

                      const colors = getSubjectColorStyles(entry.subject_code, entry.is_lab, entry.is_open_elective);

                      return (
                        <td key={day} className="p-1.5 border-r border-slate-200 last:border-r-0">
                          <div className={`h-16 p-2 rounded-xl border text-left flex flex-col justify-between shadow-xs transition-all hover:scale-[1.02] ${colors.bg}`}>
                            <div className="flex items-center justify-between gap-1">
                              <span className="font-bold text-[11px] tracking-tight">
                                {entry.subject_code}
                              </span>
                              <span className="font-mono text-[10px] font-bold opacity-85">
                                {entry.room_number || "R201"}
                              </span>
                            </div>
                            <div className="font-semibold text-xs truncate" title={entry.subject_name}>
                              {entry.subject_name}
                            </div>
                            <div className="text-[10px] opacity-75 truncate flex items-center justify-between">
                              <span>{entry.class_name || "CSE-A"}</span>
                              <span>{entry.faculty_name ? entry.faculty_name.split(' ')[0] : ""}</span>
                            </div>
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

