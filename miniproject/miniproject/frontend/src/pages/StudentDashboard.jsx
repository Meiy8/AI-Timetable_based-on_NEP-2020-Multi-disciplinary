import React, { useState, useEffect } from 'react';
import { 
  GraduationCap, 
  Calendar, 
  Clock, 
  Download, 
  CheckCircle2, 
  Building2, 
  BookOpen, 
  DoorOpen, 
  Loader2,
  Sparkles,
  Mail
} from 'lucide-react';
import { studentsApi, timetableApi, exportApi } from '../services/api';
import { useAuth } from '../context/AuthContext';

export const StudentDashboard = () => {
  const { user } = useAuth();
  const [studentProfile, setStudentProfile] = useState(null);
  const [timetableEntries, setTimetableEntries] = useState([]);
  const [loading, setLoading] = useState(true);

  const days = ["Mon", "Tue", "Wed", "Thu", "Fri"];

  const fetchData = async () => {
    try {
      setLoading(true);
      const profRes = await studentsApi.getProfileMe();
      setStudentProfile(profRes.data);

      if (profRes.data?.class_id) {
        const ttRes = await timetableApi.getTimetable({ 
          class_id: profRes.data.class_id,
          published_only: true 
        });
        setTimetableEntries(ttRes.data || []);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const [downloading, setDownloading] = useState(false);

  const handleDownload = async (format) => {
    try {
      setDownloading(true);
      const params = {
        class_id: studentProfile?.class_id || 1
      };
      await exportApi.triggerDownload(format, params, `student_timetable_${studentProfile?.class_name || 'CSE'}`);
    } catch (err) {
      console.error("Download error:", err);
      alert("Download error: " + (err.response?.data?.detail || err.message));
    } finally {
      setDownloading(false);
    }
  };

  // Student weekly schedule grid matching reference
  const studentWeeklySchedule = [
    {
      time: "9:00 - 10:00",
      slots: {
        Mon: { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
        Tue: { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" },
        Wed: { code: "Maths", room: "R204", bg: "bg-[#e0e7ff] text-[#4338ca] border-[#c7d2fe]" },
        Thu: { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Fri: { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" }
      }
    },
    {
      time: "10:00 - 11:00",
      slots: {
        Mon: { code: "Maths", room: "R204", bg: "bg-[#e0e7ff] text-[#4338ca] border-[#c7d2fe]" },
        Tue: { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
        Wed: { code: "AI", room: "R201", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" },
        Thu: { code: "Economics", room: "R101", bg: "bg-[#f3e8ff] text-[#7e22ce] border-[#e9d5ff]" },
        Fri: { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" }
      }
    },
    {
      time: "11:00 - 12:00",
      slots: {
        Mon: { code: "Economics", room: "R101", bg: "bg-[#f3e8ff] text-[#7e22ce] border-[#e9d5ff]" },
        Tue: { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Wed: { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
        Thu: { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" },
        Fri: { code: "Maths", room: "R204", bg: "bg-[#e0e7ff] text-[#4338ca] border-[#c7d2fe]" }
      }
    },
    {
      time: "12:00 - 01:00",
      isLunch: true
    },
    {
      time: "02:00 - 03:00",
      slots: {
        Mon: { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Tue: { code: "Lab", room: "Lab 1", bg: "bg-[#e0f2fe] text-[#0369a1] border-[#bae6fd]" },
        Wed: { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Thu: { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
        Fri: { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" }
      }
    },
    {
      time: "03:00 - 04:00",
      slots: {
        Mon: { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Tue: { code: "Lab", room: "Lab 1", bg: "bg-[#e0f2fe] text-[#0369a1] border-[#bae6fd]" },
        Wed: { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
        Thu: { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
        Fri: { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" }
      }
    }
  ];

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      
      {/* Student Profile Header Banner */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-blue-600 border-2 border-blue-400/40 flex items-center justify-center text-white text-lg font-bold shadow-md shadow-blue-600/20 flex-shrink-0">
            {studentProfile?.name ? studentProfile.name.split(' ').map(n=>n[0]).join('') : "JP"}
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
              {studentProfile?.name || "Jeevan Prakash"}
            </h1>
            <p className="text-xs text-slate-500 mt-0.5 font-mono">
              Reg No: {studentProfile?.register_number || "6178232102054"}
            </p>
            <p className="text-xs text-slate-600 font-medium mt-0.5">
              {studentProfile?.department_code || "CSE"} | Year: {studentProfile?.year || 2} | Semester: {studentProfile?.semester || 3} | Section: {studentProfile?.class_name || "A"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => window.dispatchEvent(new CustomEvent('open-email-settings'))}
            className="px-3.5 py-1.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 text-xs font-semibold shadow-xs transition-all flex items-center gap-1.5"
          >
            <Mail className="w-3.5 h-3.5 text-blue-600" />
            <span>Email Settings</span>
          </button>
          <span className="px-3.5 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-semibold flex items-center gap-1.5">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>Class Timetable Enrolled</span>
          </span>
        </div>
      </div>

      {/* Weekly Timetable Grid */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">Weekly Timetable</h3>
          <a href="/timetable" className="text-xs text-blue-600 hover:underline font-semibold">
            View Full Timetable
          </a>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden text-slate-800">
          <table className="w-full border-collapse text-center text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 font-bold text-slate-600">
                <th className="py-2.5 px-3 w-28 text-left border-r border-slate-200">Time</th>
                {days.map(d => (
                  <th key={d} className="py-2.5 px-2 border-r border-slate-200 last:border-r-0 font-bold">
                    {d}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {studentWeeklySchedule.map((row, idx) => {
                if (row.isLunch) {
                  return (
                    <tr key="lunch" className="bg-slate-100/70 font-semibold text-slate-500 italic">
                      <td className="py-2 px-3 text-left font-mono border-r border-slate-200 text-[11px] bg-slate-50">
                        {row.time}
                      </td>
                      <td colSpan={days.length} className="py-2 px-3 text-center">
                        Lunch Break
                      </td>
                    </tr>
                  );
                }

                return (
                  <tr key={idx}>
                    <td className="py-2.5 px-3 text-left font-mono font-semibold text-slate-600 border-r border-slate-200 bg-slate-50 text-[11px]">
                      {row.time}
                    </td>
                    {days.map(day => {
                      const item = row.slots?.[day];
                      if (!item) {
                        return (
                          <td key={day} className="p-1.5 border-r border-slate-200 last:border-r-0 text-slate-400 text-xs">
                            Free
                          </td>
                        );
                      }
                      return (
                        <td key={day} className="p-1.5 border-r border-slate-200 last:border-r-0">
                          <div className={`p-2 rounded-lg border text-left shadow-xs ${item.bg}`}>
                            <div className="font-bold text-[11px]">{item.code}</div>
                            <div className="text-[10px] opacity-80">{item.room}</div>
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

      {/* Today's Timetable Section & Download Buttons */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Today's Timetable — <span className="text-blue-600 font-semibold">Wednesday, 24 Sep 2026</span>
            </h3>
          </div>

          {/* Download Timetable Buttons */}
          <div className="flex items-center gap-3">
            <span className="text-xs text-slate-500 font-medium">Download Timetable:</span>
            <button
              onClick={() => handleDownload('pdf')}
              className="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm transition-all flex items-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>PDF</span>
            </button>
            <button
              onClick={() => handleDownload('excel')}
              className="px-3.5 py-1.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-sm transition-all flex items-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Excel</span>
            </button>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden text-slate-800">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 font-bold text-slate-600">
                <th className="py-3 px-4">Time</th>
                <th className="py-3 px-4">Course</th>
                <th className="py-3 px-4">Room/Lab</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">09:00 - 10:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">Mathematics</td>
                <td className="py-3 px-4 font-mono font-semibold text-blue-600">R204</td>
              </tr>
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">10:00 - 11:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">Artificial Intelligence</td>
                <td className="py-3 px-4 font-mono font-semibold text-blue-600">R201</td>
              </tr>
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">02:00 - 04:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">DBMS Lab</td>
                <td className="py-3 px-4 font-mono font-semibold text-purple-600">Lab 1</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
};

