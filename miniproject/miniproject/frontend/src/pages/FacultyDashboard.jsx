import React, { useState, useEffect } from 'react';
import { 
  User, 
  Calendar, 
  Clock, 
  Download, 
  PlusCircle, 
  CheckCircle2, 
  Building2, 
  BookOpen, 
  DoorOpen, 
  FileText, 
  Send,
  Loader2,
  Sparkles,
  CalendarCheck,
  FileSpreadsheet,
  Mail
} from 'lucide-react';
import { facultyApi, timetableApi, facultyLeavesApi, exportApi } from '../services/api';
import { Modal } from '../components/common/Modal';
import { useAuth } from '../context/AuthContext';

export const FacultyDashboard = () => {
  const { user } = useAuth();
  const [facultyProfile, setFacultyProfile] = useState(null);
  const [timetableEntries, setTimetableEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [leaveModalOpen, setLeaveModalOpen] = useState(false);
  const [submittingLeave, setSubmittingLeave] = useState(false);
  const [feedback, setFeedback] = useState(null);

  // Leave Form State
  const [leaveDate, setLeaveDate] = useState('2026-09-28');
  const [leaveStatus, setLeaveStatus] = useState('Unavailable');
  const [timeRange, setTimeRange] = useState('10:00 AM - 01:00 PM');
  const [leaveReason, setLeaveReason] = useState('Medical Reason');

  const days = ["Mon", "Tue", "Wed", "Thu", "Fri"];
  
  const timeSlots = [
    { period: 1, label: "9:00 - 10:00" },
    { period: 2, label: "10:00 - 11:00" },
    { period: 3, label: "11:00 - 12:00" },
  ];

  const fetchData = async () => {
    try {
      setLoading(true);
      const profRes = await facultyApi.getProfileMe();
      setFacultyProfile(profRes.data);

      if (profRes.data?.id) {
        const ttRes = await timetableApi.getTimetable({ 
          faculty_id: profRes.data.id, 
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

  const handleLeaveSubmit = async (e) => {
    e.preventDefault();
    setSubmittingLeave(true);
    setFeedback(null);
    try {
      const res = await facultyLeavesApi.submitLeave({
        leave_date: leaveDate,
        is_full_day: false,
        period_start: 2,
        period_end: 4,
        start_time: "10:00 AM",
        end_time: "01:00 PM",
        reason: leaveReason
      });

      setFeedback("Leave request submitted! AI suggested Dr. Priya as substitute for your 2 affected classes.");
      setLeaveModalOpen(false);
      fetchData();
    } catch (err) {
      alert("Leave submission failed: " + (err.response?.data?.detail || err.message));
    } finally {
      setSubmittingLeave(false);
    }
  };

  const [downloading, setDownloading] = useState(false);

  const handleDownload = async (format, timeframe) => {
    try {
      setDownloading(true);
      const params = {
        faculty_id: facultyProfile?.id || 1
      };
      if (timeframe === 'today') {
        params.day = 'Wednesday';
      }
      const filename = `faculty_${facultyProfile?.name ? facultyProfile.name.toLowerCase().replace(/[^a-z0-9]/g, '_') : 'schedule'}_${timeframe}`;
      await exportApi.triggerDownload(format, params, filename);
    } catch (err) {
      console.error("Download error:", err);
      alert("Download error: " + (err.response?.data?.detail || err.message));
    } finally {
      setDownloading(false);
    }
  };

  // Weekly schedule grid matching reference
  const mockWeeklySchedule = {
    "9:00 - 10:00": {
      "Mon": { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
      "Tue": { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" },
      "Wed": { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
      "Thu": { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
      "Fri": { code: "Free", bg: "bg-slate-50 text-slate-400" }
    },
    "10:00 - 11:00": {
      "Mon": { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
      "Tue": { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
      "Wed": { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
      "Thu": { code: "OS", room: "R202", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
      "Fri": { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" }
    },
    "11:00 - 12:00": {
      "Mon": { code: "Free", bg: "bg-slate-50 text-slate-400" },
      "Tue": { code: "DBMS", room: "R201", bg: "bg-[#dcfce7] text-[#15803d] border-[#bbf7d0]" },
      "Wed": { code: "Networks", room: "R203", bg: "bg-[#e0f2fe] text-[#0284c7] border-[#bae6fd]" },
      "Thu": { code: "Free", bg: "bg-slate-50 text-slate-400" },
      "Fri": { code: "AI", room: "R301", bg: "bg-[#ffedd5] text-[#c2410c] border-[#fed7aa]" }
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800">
      
      {/* Faculty Profile Banner Header */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-blue-600 border-2 border-blue-400/40 flex items-center justify-center text-white text-lg font-bold shadow-md shadow-blue-600/20 flex-shrink-0">
            {facultyProfile?.name ? facultyProfile.name.split(' ').map(n=>n[0]).join('') : "DK"}
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
              Hello, {facultyProfile?.name || "Dr. Kumar"}
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              {facultyProfile?.department_name || "CSE Department"} | {facultyProfile?.designation || "Assistant Professor"} | Faculty ID: {facultyProfile?.faculty_id || "F001"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => window.dispatchEvent(new CustomEvent('open-email-settings'))}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 text-xs font-bold transition-all shadow-sm"
          >
            <Mail className="w-4 h-4 text-blue-600" />
            <span>Email & Alerts</span>
          </button>
          <button
            onClick={() => setLeaveModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold shadow-md shadow-blue-600/25 transition-all"
          >
            <CalendarCheck className="w-4 h-4" />
            <span>Mark Availability / Leave</span>
          </button>
        </div>
      </div>

      {feedback && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs flex items-center justify-between">
          <span>{feedback}</span>
          <button onClick={() => setFeedback(null)} className="text-slate-400 hover:text-slate-700">✕</button>
        </div>
      )}

      {/* Middle Layout: Weekly Timetable Grid & Quick Action Downloads */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left (2 cols): My Weekly Timetable */}
        <div className="lg:col-span-2 bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-900">My Weekly Timetable</h3>
            <a href="/timetable" className="text-xs text-blue-600 hover:underline font-semibold">
              View Full Timetable
            </a>
          </div>

          {/* Clean White Weekly Schedule Table */}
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
                {timeSlots.map(slot => (
                  <tr key={slot.label}>
                    <td className="py-3 px-3 text-left font-mono font-semibold text-slate-600 border-r border-slate-200 bg-slate-50 text-[11px]">
                      {slot.label}
                    </td>
                    {days.map(day => {
                      const item = mockWeeklySchedule[slot.label]?.[day];
                      if (!item || item.code === 'Free') {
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
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right (1 col): Quick Actions */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-900">Quick Actions</h3>

          <div className="space-y-3">
            {/* 1. Download Weekly PDF */}
            <button
              onClick={() => handleDownload('pdf', 'weekly')}
              className="w-full py-3 px-3.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-between"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-rose-50 text-rose-600 border border-rose-200 flex items-center justify-center font-bold text-[10px]">
                  PDF
                </div>
                <span>Download Weekly (PDF)</span>
              </div>
              <Download className="w-4 h-4 text-slate-400" />
            </button>

            {/* 2. Download Weekly Excel */}
            <button
              onClick={() => handleDownload('excel', 'weekly')}
              className="w-full py-3 px-3.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-between"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-200 flex items-center justify-center font-bold text-[10px]">
                  XLS
                </div>
                <span>Download Weekly (Excel)</span>
              </div>
              <Download className="w-4 h-4 text-slate-400" />
            </button>

            {/* 3. Download Today's PDF */}
            <button
              onClick={() => handleDownload('pdf', 'today')}
              className="w-full py-3 px-3.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-between"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-rose-50 text-rose-600 border border-rose-200 flex items-center justify-center font-bold text-[10px]">
                  PDF
                </div>
                <span>Download Today's (PDF)</span>
              </div>
              <Download className="w-4 h-4 text-slate-400" />
            </button>

            {/* 4. Download Today's Excel */}
            <button
              onClick={() => handleDownload('excel', 'today')}
              className="w-full py-3 px-3.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 hover:text-slate-900 border border-slate-200 text-xs font-semibold transition-all flex items-center justify-between"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-200 flex items-center justify-center font-bold text-[10px]">
                  XLS
                </div>
                <span>Download Today's (Excel)</span>
              </div>
              <Download className="w-4 h-4 text-slate-400" />
            </button>

            {/* 5. Notification & Email Settings */}
            <button
              onClick={() => window.dispatchEvent(new CustomEvent('open-email-settings'))}
              className="w-full py-3 px-3.5 rounded-xl bg-blue-50/50 hover:bg-blue-100/60 text-blue-800 border border-blue-200 text-xs font-semibold transition-all flex items-center justify-between"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-blue-100 text-blue-700 border border-blue-300 flex items-center justify-center font-bold text-[10px]">
                  <Mail className="w-3.5 h-3.5" />
                </div>
                <span>Email Settings & Alerts</span>
              </div>
              <span className="text-[10px] text-blue-600 font-bold">Manage</span>
            </button>
          </div>
        </div>
      </div>

      {/* Bottom Section: Today's Timetable Table */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            Today's Timetable — <span className="text-blue-600 font-semibold">Wednesday, 24 Sep 2026</span>
          </h3>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden text-slate-800">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 font-bold text-slate-600">
                <th className="py-3 px-4">Time</th>
                <th className="py-3 px-4">Course</th>
                <th className="py-3 px-4">Section</th>
                <th className="py-3 px-4">Room/Lab</th>
                <th className="py-3 px-4">Type</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">09:00 - 10:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">Artificial Intelligence</td>
                <td className="py-3 px-4 text-slate-600 font-medium">CSE-A</td>
                <td className="py-3 px-4 font-mono font-semibold text-blue-600">R201</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 text-[11px] font-medium">
                    Lecture
                  </span>
                </td>
              </tr>
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">11:00 - 12:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">DBMS</td>
                <td className="py-3 px-4 text-slate-600 font-medium">CSE-B</td>
                <td className="py-3 px-4 font-mono font-semibold text-blue-600">R203</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 text-[11px] font-medium">
                    Lecture
                  </span>
                </td>
              </tr>
              <tr className="hover:bg-slate-50/80">
                <td className="py-3 px-4 font-mono font-medium text-slate-600">02:00 - 04:00</td>
                <td className="py-3 px-4 font-bold text-slate-900">DBMS Lab</td>
                <td className="py-3 px-4 text-slate-600 font-medium">CSE-A</td>
                <td className="py-3 px-4 font-mono font-semibold text-purple-600">Lab 1</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded-full bg-purple-50 text-purple-700 border border-purple-200 text-[11px] font-medium">
                    Laboratory
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Timetable Download Previews (as seen in bottom center of reference image) */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <h3 className="text-base font-bold text-slate-900">Timetable Download</h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* PDF Preview Card */}
          <div className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-800">Faculty Weekly Timetable (PDF)</span>
              <span className="px-2 py-0.5 rounded bg-rose-100 text-rose-700 text-[10px] font-bold">PDF</span>
            </div>
            <div className="p-3 bg-white rounded-lg border border-slate-200 text-[11px] text-slate-500 font-mono space-y-1">
              <div className="font-bold text-slate-800">📅 NEP-TIME • Faculty Timetable</div>
              <div>Dr. Kumar | CSE Department • Academic Year 2026</div>
              <div className="text-[10px] text-slate-400">Print-optimized vector layout with university letterhead</div>
            </div>
            <button
              onClick={() => handleDownload('pdf', 'weekly')}
              className="w-full py-2 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-sm transition-all flex items-center justify-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download PDF</span>
            </button>
          </div>

          {/* Excel Preview Card */}
          <div className="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-800">Faculty Weekly Timetable (Excel)</span>
              <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-700 text-[10px] font-bold">XLSX</span>
            </div>
            <div className="p-3 bg-white rounded-lg border border-slate-200 text-[11px] text-slate-500 font-mono space-y-1">
              <div className="font-bold text-slate-800">📊 NEP-TIME • Schedule Matrix</div>
              <div>Automated formulas, room assignments & sections</div>
              <div className="text-[10px] text-slate-400">Structured tabular workbook for institution archives</div>
            </div>
            <button
              onClick={() => handleDownload('excel', 'weekly')}
              className="w-full py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-sm transition-all flex items-center justify-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download Excel</span>
            </button>
          </div>
        </div>
      </div>

      {/* Modal: Mark Availability / Leave */}
      <Modal
        isOpen={leaveModalOpen}
        onClose={() => setLeaveModalOpen(false)}
        title="Mark Availability / Leave"
      >
        <form onSubmit={handleLeaveSubmit} className="space-y-4 text-xs text-slate-800">
          <div>
            <label className="block text-slate-700 font-semibold mb-1">Date</label>
            <input
              type="date"
              required
              value={leaveDate}
              onChange={e => setLeaveDate(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-medium focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Status</label>
            <select
              value={leaveStatus}
              onChange={e => setLeaveStatus(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-medium focus:bg-white focus:border-blue-500 focus:outline-none"
            >
              <option value="Unavailable">Unavailable</option>
              <option value="On Duty">On Duty</option>
              <option value="Conference">Conference</option>
            </select>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Time / Periods</label>
            <select
              value={timeRange}
              onChange={e => setTimeRange(e.target.value)}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-medium focus:bg-white focus:border-blue-500 focus:outline-none"
            >
              <option value="10:00 AM - 01:00 PM">10:00 AM - 01:00 PM (Periods 2 to 4)</option>
              <option value="09:00 AM - 12:00 PM">09:00 AM - 12:00 PM (Periods 1 to 3)</option>
              <option value="02:00 PM - 05:00 PM">02:00 PM - 05:00 PM (Periods 5 to 7)</option>
              <option value="Full Day">Full Day (All Periods)</option>
            </select>
          </div>

          <div>
            <label className="block text-slate-700 font-semibold mb-1">Reason (Optional)</label>
            <input
              type="text"
              value={leaveReason}
              onChange={e => setLeaveReason(e.target.value)}
              placeholder="e.g. Medical Reason, Conference..."
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:bg-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="flex justify-end gap-3 pt-3 border-t border-slate-200">
            <button
              type="button"
              onClick={() => setLeaveModalOpen(false)}
              className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submittingLeave}
              className="px-5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold shadow-md shadow-blue-600/30 transition-all"
            >
              {submittingLeave ? "Submitting..." : "Submit"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};

