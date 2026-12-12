import React, { useState, useEffect } from 'react';
import { 
  Clock, 
  Calendar, 
  Download, 
  Building2, 
  DoorOpen, 
  BookOpen, 
  Sparkles, 
  CheckCircle2, 
  AlertCircle,
  FileSpreadsheet,
  FileText,
  User
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { facultyApi, studentsApi, timetableApi, exportApi } from '../services/api';

export const TodayTimetablePage = () => {
  const { user, activeRole } = useAuth();
  const currentRole = user?.role || activeRole;
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);

  const todayDate = new Date();
  const dayNames = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const currentDayName = dayNames[todayDate.getDay()] === "Sunday" ? "Monday" : dayNames[todayDate.getDay()];
  const formattedDate = todayDate.toLocaleDateString('en-US', { 
    weekday: 'long', 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric' 
  });

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        setLoading(true);
        if (currentRole === 'faculty') {
          const res = await facultyApi.getProfileMe();
          setProfile(res.data);
        } else if (currentRole === 'student') {
          const res = await studentsApi.getProfileMe();
          setProfile(res.data);
        }
      } catch (err) {
        console.error("Profile load error:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, [currentRole]);

  const handleDownload = async (format) => {
    try {
      setDownloading(true);
      const params = { day: currentDayName };
      if (currentRole === 'faculty') {
        params.faculty_id = profile?.id || user?.faculty_id || 1;
      } else {
        params.class_id = profile?.class_id || user?.class_id || 1;
      }
      const filename = `today_schedule_${currentRole}_${currentDayName.toLowerCase()}`;
      await exportApi.triggerDownload(format, params, filename);
    } catch (err) {
      console.error("Download error:", err);
      alert("Download error: " + (err.response?.data?.detail || err.message));
    } finally {
      setDownloading(false);
    }
  };

  // Dedicated Today slots for Faculty
  const facultyTodaySlots = [
    { period: 1, time: "09:00 - 10:00", course: "Artificial Intelligence", code: "CS501", section: "CSE-A", room: "R201", type: "Lecture", status: "Completed" },
    { period: 2, time: "10:00 - 11:00", course: "Free Period / Office Hour", code: "—", section: "—", room: "Faculty Cabin 4", type: "Available", status: "Completed" },
    { period: 3, time: "11:00 - 12:00", course: "Database Management Systems", code: "CS402", section: "CSE-B", room: "R203", type: "Lecture", status: "In Progress" },
    { period: "Lunch", time: "12:00 - 01:00", course: "Faculty Lunch Break", code: "BREAK", section: "—", room: "Cafeteria", type: "Break", status: "Upcoming" },
    { period: 5, time: "02:00 - 04:00", course: "DBMS Advanced Lab", code: "CS402L", section: "CSE-A (Batch 1)", room: "Lab 1", type: "Laboratory", status: "Upcoming" },
    { period: 7, time: "04:00 - 05:00", course: "Multidisciplinary Mentorship", code: "NEP301", section: "Open Elective", room: "Seminar Hall A", type: "Seminar", status: "Upcoming" },
  ];

  // Dedicated Today slots for Student
  const studentTodaySlots = [
    { period: 1, time: "09:00 - 10:00", course: "Mathematics III (Applied Linear Algebra)", code: "MA301", faculty: "Dr. Sunita Rao", room: "R204", type: "Lecture", status: "Completed" },
    { period: 2, time: "10:00 - 11:00", course: "Artificial Intelligence & Ethics", code: "CS501", faculty: "Dr. A. Kumar", room: "R201", type: "Lecture", status: "Completed" },
    { period: 3, time: "11:00 - 12:00", course: "Database Management Systems", code: "CS402", faculty: "Dr. A. Kumar", room: "R201", type: "Lecture", status: "In Progress" },
    { period: "Lunch", time: "12:00 - 01:00", course: "Lunch Break", code: "BREAK", faculty: "—", room: "Student Center", type: "Break", status: "Upcoming" },
    { period: 5, time: "02:00 - 04:00", course: "DBMS Hands-on Laboratory", code: "CS402L", faculty: "Dr. A. Kumar & Lab Tech", room: "Lab 1", type: "Laboratory", status: "Upcoming" },
    { period: 7, time: "04:00 - 05:00", course: "Environmental Science (NEP Multidisciplinary)", code: "NEP102", faculty: "Prof. Ananya Sen", room: "R102", type: "Lecture", status: "Upcoming" },
  ];

  const activeSlots = currentRole === 'faculty' ? facultyTodaySlots : studentTodaySlots;

  return (
    <div className="space-y-6 animate-fade-in text-slate-800 max-w-6xl mx-auto">
      {/* Header Banner */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold text-blue-600 mb-1">
            <Calendar className="w-4 h-4" />
            <span>NEP 2020 Real-Time Schedule</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold text-slate-900 tracking-tight">
            Today's Timetable
          </h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            {formattedDate} • {currentRole === 'faculty' ? (profile?.name || 'Faculty Schedule') : `${profile?.name || 'Student'} • ${profile?.class_name || 'Enrolled Class'}`}
          </p>
        </div>

        {/* Download Actions */}
        <div className="flex items-center gap-2.5">
          <button
            onClick={() => handleDownload('pdf')}
            disabled={downloading}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold shadow-md shadow-rose-600/20 transition-all disabled:opacity-50"
          >
            <Download className="w-4 h-4" />
            <span>Today's PDF</span>
          </button>
          <button
            onClick={() => handleDownload('excel')}
            disabled={downloading}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold shadow-md shadow-emerald-600/20 transition-all disabled:opacity-50"
          >
            <FileSpreadsheet className="w-4 h-4" />
            <span>Today's Excel</span>
          </button>
        </div>
      </div>

      {/* Summary Stat Pills */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center font-bold">
            <Clock className="w-5 h-5" />
          </div>
          <div>
            <p className="text-[11px] text-slate-500 font-medium">Scheduled Periods</p>
            <h4 className="text-lg font-bold text-slate-900 mt-0.5">{activeSlots.filter(s => s.code !== 'BREAK' && s.type !== 'Available').length} Sessions</h4>
          </div>
        </div>

        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center font-bold">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <p className="text-[11px] text-slate-500 font-medium">Lecture Hours</p>
            <h4 className="text-lg font-bold text-slate-900 mt-0.5">3 Hours</h4>
          </div>
        </div>

        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center font-bold">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <p className="text-[11px] text-slate-500 font-medium">Lab Practical</p>
            <h4 className="text-lg font-bold text-slate-900 mt-0.5">2 Hours (Lab 1)</h4>
          </div>
        </div>

        <div className="bg-white border border-slate-200/80 rounded-2xl p-4 shadow-sm flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center font-bold">
            <DoorOpen className="w-5 h-5" />
          </div>
          <div>
            <p className="text-[11px] text-slate-500 font-medium">Current Status</p>
            <h4 className="text-lg font-bold text-amber-600 mt-0.5">In Progress</h4>
          </div>
        </div>
      </div>

      {/* Main Timeline Schedule Cards */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <h3 className="text-base font-bold text-slate-900">Period-by-Period Timeline</h3>

        <div className="space-y-3">
          {activeSlots.map((slot, index) => (
            <div 
              key={index}
              className={`p-4 rounded-xl border transition-all flex flex-col md:flex-row items-start md:items-center justify-between gap-4 ${
                slot.status === 'In Progress' 
                  ? 'border-blue-300 bg-blue-50/40 ring-2 ring-blue-500/20' 
                  : slot.type === 'Break'
                  ? 'border-slate-200 bg-slate-50/60 opacity-80'
                  : 'border-slate-200 bg-white hover:border-slate-300'
              }`}
            >
              <div className="flex items-start md:items-center gap-4">
                <div className={`px-3 py-2 rounded-xl text-center min-w-[100px] border ${
                  slot.status === 'In Progress' ? 'bg-blue-600 text-white border-blue-600' : 'bg-slate-50 border-slate-200 text-slate-700'
                }`}>
                  <span className="block text-xs font-bold font-mono">{slot.time}</span>
                  <span className="block text-[10px] opacity-80 mt-0.5">
                    {slot.period === 'Lunch' ? 'Break' : `Period ${slot.period}`}
                  </span>
                </div>

                <div>
                  <div className="flex items-center gap-2">
                    <h4 className="text-sm font-bold text-slate-900">{slot.course}</h4>
                    {slot.code !== '—' && (
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 text-slate-600 border border-slate-200">
                        {slot.code}
                      </span>
                    )}
                  </div>
                  <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 mt-1">
                    {slot.section && slot.section !== '—' && (
                      <span className="flex items-center gap-1 font-medium text-slate-600">
                        <BookOpen className="w-3.5 h-3.5 text-blue-500" />
                        <span>{slot.section}</span>
                      </span>
                    )}
                    {slot.faculty && (
                      <span className="flex items-center gap-1 font-medium text-slate-600">
                        <User className="w-3.5 h-3.5 text-indigo-500" />
                        <span>{slot.faculty}</span>
                      </span>
                    )}
                    <span className="flex items-center gap-1 font-mono font-semibold text-blue-700">
                      <DoorOpen className="w-3.5 h-3.5" />
                      <span>{slot.room}</span>
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2 self-end md:self-center">
                <span className={`px-2.5 py-1 rounded-full text-[11px] font-semibold border ${
                  slot.type === 'Laboratory'
                    ? 'bg-purple-50 text-purple-700 border-purple-200'
                    : slot.type === 'Break'
                    ? 'bg-slate-100 text-slate-600 border-slate-200'
                    : slot.type === 'Available'
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    : 'bg-blue-50 text-blue-700 border-blue-200'
                }`}>
                  {slot.type}
                </span>

                <span className={`px-2.5 py-1 rounded-full text-[11px] font-bold ${
                  slot.status === 'In Progress'
                    ? 'bg-blue-600 text-white animate-pulse'
                    : slot.status === 'Completed'
                    ? 'bg-emerald-100 text-emerald-800'
                    : 'bg-slate-100 text-slate-600'
                }`}>
                  {slot.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
