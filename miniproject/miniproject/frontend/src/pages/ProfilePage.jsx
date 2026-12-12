import React, { useState, useEffect } from 'react';
import { 
  User, 
  Mail, 
  Building2, 
  GraduationCap, 
  BookOpen, 
  Calendar, 
  Clock, 
  Shield, 
  CheckCircle2, 
  AlertCircle, 
  Key, 
  Edit3,
  Sparkles,
  Award
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { facultyApi, studentsApi, emailSettingsApi } from '../services/api';

export const ProfilePage = () => {
  const { user, activeRole } = useAuth();
  const currentRole = user?.role || activeRole || 'student';
  const [profile, setProfile] = useState(null);
  const [emailSetting, setEmailSetting] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        if (currentRole === 'faculty') {
          const res = await facultyApi.getProfileMe();
          setProfile(res.data);
        } else if (currentRole === 'student') {
          const res = await studentsApi.getProfileMe();
          setProfile(res.data);
        }

        const emailRes = await emailSettingsApi.getSettings();
        setEmailSetting(emailRes.data);
      } catch (err) {
        console.error("Profile load error:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [currentRole]);

  const initials = user?.full_name 
    ? user.full_name.trim().split(/\s+/).map(n => n[0]).slice(0, 2).join('').toUpperCase()
    : currentRole === 'faculty' ? 'FA' : currentRole === 'student' ? 'ST' : 'AD';

  return (
    <div className="space-y-6 animate-fade-in text-slate-800 max-w-4xl mx-auto">
      {/* Profile Header Card */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col sm:flex-row items-center gap-6">
        <div className="w-20 h-20 rounded-2xl bg-blue-600 border-4 border-blue-100 flex items-center justify-center text-white text-2xl font-bold shadow-lg shadow-blue-600/30 flex-shrink-0">
          {initials}
        </div>

        <div className="flex-1 text-center sm:text-left space-y-1">
          <div className="flex flex-col sm:flex-row sm:items-center gap-2 justify-between">
            <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
              {user?.full_name || (currentRole === 'faculty' ? 'Dr. A. Kumar' : currentRole === 'student' ? 'Aarav Mehta' : 'System Administrator')}
            </h1>
            <span className="inline-flex self-center sm:self-auto items-center px-3 py-1 rounded-full text-xs font-bold capitalize bg-blue-50 text-blue-700 border border-blue-200">
              {currentRole} Account
            </span>
          </div>

          <p className="text-xs text-slate-500 font-mono">
            {currentRole === 'faculty' 
              ? `Faculty ID: ${profile?.faculty_id || 'FAC-CSE-001'} • ${profile?.designation || 'Associate Professor'}`
              : currentRole === 'student'
              ? `Register No: ${profile?.register_number || '2024BCSE001'} • Year ${profile?.year || 2}, Sem ${profile?.semester || 3}`
              : `Username: ${user?.username || 'admin'}`
            }
          </p>

          <p className="text-xs text-slate-600 font-medium">
            {profile?.department_name || (currentRole === 'faculty' ? 'Computer Science & Engineering' : currentRole === 'student' ? 'CSE Department • Section A' : 'Academic Administration')}
          </p>
        </div>
      </div>

      {/* Profile Details Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Contact & Email Settings Card */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Mail className="w-4 h-4 text-blue-600" />
              <span>Email & Notification Address</span>
            </h3>
            <button
              onClick={() => window.dispatchEvent(new CustomEvent('open-email-settings'))}
              className="text-xs text-blue-600 hover:text-blue-700 font-bold hover:underline flex items-center gap-1"
            >
              <Edit3 className="w-3.5 h-3.5" />
              <span>Edit</span>
            </button>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3 text-xs">
            <div>
              <span className="text-slate-500 block font-medium">Verified Alert Recipient:</span>
              <span className="text-slate-900 font-semibold font-mono text-sm">
                {emailSetting?.email || user?.email || 'No email configured'}
              </span>
            </div>

            <div className="flex items-center gap-2 pt-1 border-t border-slate-200">
              <span className="text-slate-500 font-medium">Verification Status:</span>
              {emailSetting?.is_verified ? (
                <span className="inline-flex items-center gap-1 text-emerald-700 font-bold bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200 text-[11px]">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>Verified</span>
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 text-amber-700 font-bold bg-amber-50 px-2.5 py-0.5 rounded-full border border-amber-200 text-[11px]">
                  <AlertCircle className="w-3.5 h-3.5" />
                  <span>Unverified</span>
                </span>
              )}
            </div>

            <div className="text-[11px] text-slate-500">
              Timetable revisions, substitution notices, and leave approvals are dispatched to this address.
            </div>
          </div>
        </div>

        {/* Academic Details Card */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <GraduationCap className="w-4 h-4 text-blue-600" />
            <span>Academic Affiliation</span>
          </h3>

          <div className="divide-y divide-slate-100 text-xs">
            <div className="py-2.5 flex items-center justify-between">
              <span className="text-slate-500 font-medium">Institution</span>
              <span className="font-semibold text-slate-900">National Institute of Technical Studies</span>
            </div>
            <div className="py-2.5 flex items-center justify-between">
              <span className="text-slate-500 font-medium">Framework</span>
              <span className="font-semibold text-blue-600">NEP 2020 Multidisciplinary</span>
            </div>
            <div className="py-2.5 flex items-center justify-between">
              <span className="text-slate-500 font-medium">Academic Year</span>
              <span className="font-semibold text-slate-900">2026 - 2027 (Odd Semester)</span>
            </div>
            <div className="py-2.5 flex items-center justify-between">
              <span className="text-slate-500 font-medium">Status</span>
              <span className="font-semibold text-emerald-600">Active & Enrolled</span>
            </div>
          </div>
        </div>
      </div>

      {/* Courses / Subjects Overview */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-4">
        <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-blue-600" />
          <span>{currentRole === 'faculty' ? 'Assigned Teaching Subjects' : 'Enrolled Semester Courses'}</span>
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          <div className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
            <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-blue-100 text-blue-700">CS501</span>
            <h4 className="font-bold text-slate-900">Artificial Intelligence</h4>
            <p className="text-[11px] text-slate-500">Lecture • 4 Hours / Week</p>
          </div>

          <div className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
            <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-100 text-emerald-700">CS402</span>
            <h4 className="font-bold text-slate-900">Database Management Systems</h4>
            <p className="text-[11px] text-slate-500">Lecture • 3 Hours / Week</p>
          </div>

          <div className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/50 space-y-1">
            <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-purple-100 text-purple-700">CS402L</span>
            <h4 className="font-bold text-slate-900">DBMS Laboratory</h4>
            <p className="text-[11px] text-slate-500">Laboratory • 2 Hours / Week</p>
          </div>
        </div>
      </div>
    </div>
  );
};
