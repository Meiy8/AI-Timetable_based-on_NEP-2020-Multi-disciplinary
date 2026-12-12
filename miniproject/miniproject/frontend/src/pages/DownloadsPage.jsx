import React, { useState, useEffect } from 'react';
import { 
  Download, 
  FileText, 
  FileSpreadsheet, 
  Calendar, 
  Clock, 
  Building2, 
  Sparkles, 
  CheckCircle2,
  Printer,
  Layers
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { exportApi, facultyApi, studentsApi } from '../services/api';

export const DownloadsPage = () => {
  const { user, activeRole } = useAuth();
  const currentRole = user?.role || activeRole || 'student';
  const [profile, setProfile] = useState(null);
  const [downloading, setDownloading] = useState(null);

  useEffect(() => {
    const fetchProf = async () => {
      try {
        if (currentRole === 'faculty') {
          const res = await facultyApi.getProfileMe();
          setProfile(res.data);
        } else if (currentRole === 'student') {
          const res = await studentsApi.getProfileMe();
          setProfile(res.data);
        }
      } catch (err) {
        console.error("Profile load err:", err);
      }
    };
    fetchProf();
  }, [currentRole]);

  const handleDownload = async (format, timeframe, key) => {
    try {
      setDownloading(key);
      const params = {};
      if (timeframe === 'today') {
        params.day = 'Wednesday';
      }
      if (currentRole === 'faculty') {
        params.faculty_id = profile?.id || user?.faculty_id || 1;
      } else {
        params.class_id = profile?.class_id || user?.class_id || 1;
      }

      const filename = `${currentRole}_${timeframe}_timetable`;
      await exportApi.triggerDownload(format, params, filename);
    } catch (err) {
      console.error("Export error:", err);
      alert("Download error: " + (err.response?.data?.detail || err.message));
    } finally {
      setDownloading(null);
    }
  };

  return (
    <div className="space-y-6 animate-fade-in text-slate-800 max-w-5xl mx-auto">
      {/* Header Banner */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold text-blue-600 mb-1">
            <Download className="w-4 h-4" />
            <span>NEP-TIME Document Services</span>
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Timetable Downloads & Exports
          </h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Export vector-quality PDF printouts and structured Excel workbooks for your personal schedule
          </p>
        </div>
      </div>

      {/* 4 Download Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        
        {/* 1. Weekly Timetable PDF */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4 hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-rose-50 border border-rose-200 flex items-center justify-center text-rose-600 font-black text-sm">
                PDF
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Weekly Timetable (PDF)</h3>
                <p className="text-xs text-slate-500">Vector layout with institution header</p>
              </div>
            </div>
            <span className="px-2.5 py-0.5 rounded bg-rose-100 text-rose-700 text-[10px] font-bold">PDF</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl text-xs text-slate-600 font-mono space-y-1">
            <div>📄 Format: Letter / Landscape Orientation</div>
            <div>🏛️ Includes: University Seal, Room Numbers, Course Codes</div>
            <div>🖨️ Best for: Wall printout, notice board, or mobile offline view</div>
          </div>

          <button
            onClick={() => handleDownload('pdf', 'weekly', 'pdf_weekly')}
            disabled={downloading === 'pdf_weekly'}
            className="w-full py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-md shadow-rose-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <Download className="w-4 h-4" />
            <span>{downloading === 'pdf_weekly' ? 'Generating PDF...' : 'Download Weekly PDF'}</span>
          </button>
        </div>

        {/* 2. Weekly Timetable Excel */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4 hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 font-black text-sm">
                XLS
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Weekly Schedule Matrix (Excel)</h3>
                <p className="text-xs text-slate-500">Structured XLSX spreadsheet</p>
              </div>
            </div>
            <span className="px-2.5 py-0.5 rounded bg-emerald-100 text-emerald-700 text-[10px] font-bold">XLSX</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl text-xs text-slate-600 font-mono space-y-1">
            <div>📊 Format: OpenXML Workbook (.xlsx)</div>
            <div>🔢 Includes: Slot Matrix, Period Breakdowns, Formulas</div>
            <div>💼 Best for: Personal calendar import, spreadsheet archiving</div>
          </div>

          <button
            onClick={() => handleDownload('excel', 'weekly', 'excel_weekly')}
            disabled={downloading === 'excel_weekly'}
            className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <Download className="w-4 h-4" />
            <span>{downloading === 'excel_weekly' ? 'Generating Excel...' : 'Download Weekly Excel'}</span>
          </button>
        </div>

        {/* 3. Today's Timetable PDF */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4 hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-rose-50 border border-rose-200 flex items-center justify-center text-rose-600 font-black text-sm">
                PDF
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Today's Daily Timetable (PDF)</h3>
                <p className="text-xs text-slate-500">Focused single-day agenda printout</p>
              </div>
            </div>
            <span className="px-2.5 py-0.5 rounded bg-rose-100 text-rose-700 text-[10px] font-bold">PDF</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl text-xs text-slate-600 font-mono space-y-1">
            <div>📅 Focus: Today's scheduled sessions only</div>
            <div>⏱️ Includes: Room numbers, lab halls, break timings</div>
            <div>📱 Best for: Daily desktop desk reference or phone screenshot</div>
          </div>

          <button
            onClick={() => handleDownload('pdf', 'today', 'pdf_today')}
            disabled={downloading === 'pdf_today'}
            className="w-full py-2.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white font-bold text-xs shadow-md shadow-rose-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <Download className="w-4 h-4" />
            <span>{downloading === 'pdf_today' ? 'Generating PDF...' : 'Download Today\'s PDF'}</span>
          </button>
        </div>

        {/* 4. Today's Timetable Excel */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4 hover:shadow-md transition-shadow">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 font-black text-sm">
                XLS
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">Today's Daily Timetable (Excel)</h3>
                <p className="text-xs text-slate-500">Single-day schedule tabular sheet</p>
              </div>
            </div>
            <span className="px-2.5 py-0.5 rounded bg-emerald-100 text-emerald-700 text-[10px] font-bold">XLSX</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl text-xs text-slate-600 font-mono space-y-1">
            <div>📊 Focus: Today's periods, times & room allocations</div>
            <div>📈 Includes: Lecture type and duration tags</div>
            <div>📝 Best for: Tabular tracking and personal attendance logs</div>
          </div>

          <button
            onClick={() => handleDownload('excel', 'today', 'excel_today')}
            disabled={downloading === 'excel_today'}
            className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs shadow-md shadow-emerald-600/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <Download className="w-4 h-4" />
            <span>{downloading === 'excel_today' ? 'Generating Excel...' : 'Download Today\'s Excel'}</span>
          </button>
        </div>

      </div>
    </div>
  );
};
