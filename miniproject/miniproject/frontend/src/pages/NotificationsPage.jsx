import React, { useState, useEffect } from 'react';
import { 
  Bell, 
  Mail, 
  Calendar, 
  UserCheck, 
  Clock, 
  CheckCircle2, 
  AlertTriangle, 
  Shield, 
  Filter, 
  RefreshCw,
  Search,
  ExternalLink
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { emailSettingsApi } from '../services/api';

export const NotificationsPage = () => {
  const { user, activeRole } = useAuth();
  const currentRole = user?.role || activeRole;
  const [filter, setFilter] = useState('all');
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  // Seed standard notifications tailored to user
  const initialNotifications = [
    {
      id: 1,
      title: "Timetable Version 14 Published",
      category: "timetable_change",
      time: "10 mins ago",
      date: "Today, 10:30 AM",
      description: "Dean of Academics published active timetable version 14. Room R201 confirmed for CS501 Artificial Intelligence.",
      isRead: false,
      tag: "Timetable"
    },
    {
      id: 2,
      title: "Leave Approval Notice",
      category: "leaves",
      time: "2 hours ago",
      date: "Today, 08:45 AM",
      description: "Dr. A. Kumar leave application for 28 Sep 2026 approved. Substitute arrangement confirmed with Dr. Priya Sundaram.",
      isRead: false,
      tag: "Leave"
    },
    {
      id: 3,
      title: "Faculty Substitution Assignment",
      category: "substitution",
      time: "Yesterday",
      date: "27 Sep, 03:15 PM",
      description: "Assigned as substitute faculty for Periods 2 & 3 in Room R203 (DBMS Practical).",
      isRead: true,
      tag: "Substitution"
    },
    {
      id: 4,
      title: "NEP 2020 Multidisciplinary Elective Schedule",
      category: "timetable_change",
      time: "2 days ago",
      date: "26 Sep, 11:00 AM",
      description: "Slot clash-free verification completed for all open electives across Engineering, Arts, and Sciences.",
      isRead: true,
      tag: "Academic"
    },
    {
      id: 5,
      title: "Email Verification Alert",
      category: "system",
      time: "3 days ago",
      date: "25 Sep, 09:30 AM",
      description: "Your notification recipient email address is active. Automated timetable change notices will be dispatched directly to your inbox.",
      isRead: true,
      tag: "Account"
    }
  ];

  const [notifications, setNotifications] = useState(initialNotifications);

  const fetchLiveLogs = async () => {
    try {
      setLoading(true);
      const res = await emailSettingsApi.getNotificationLogs();
      if (res.data && res.data.length > 0) {
        setLogs(res.data);
      }
    } catch (err) {
      console.warn("Could not load backend notification logs:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveLogs();
  }, []);

  const markAllAsRead = () => {
    setNotifications(notifications.map(n => ({ ...n, isRead: true })));
  };

  const filteredItems = notifications.filter(n => {
    if (filter === 'all') return true;
    return n.category === filter;
  });

  return (
    <div className="space-y-6 animate-fade-in text-slate-800 max-w-5xl mx-auto">
      {/* Header Banner */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold text-blue-600 mb-1">
            <Bell className="w-4 h-4" />
            <span>Institution Alert Center</span>
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
            Notifications & Alerts
          </h1>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Stay updated with timetable changes, faculty leaves, and substitution notices
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => window.dispatchEvent(new CustomEvent('open-email-settings'))}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 text-xs font-bold transition-all shadow-xs"
          >
            <Mail className="w-4 h-4 text-blue-600" />
            <span>Email Preferences</span>
          </button>
          <button
            onClick={markAllAsRead}
            className="px-3.5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold transition-all"
          >
            Mark All Read
          </button>
        </div>
      </div>

      {/* Category Filter Pills */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
        <button
          onClick={() => setFilter('all')}
          className={`px-3.5 py-2 rounded-xl font-bold transition-all ${
            filter === 'all'
              ? 'bg-blue-600 text-white shadow-md shadow-blue-600/20'
              : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
          }`}
        >
          All Notifications ({notifications.length})
        </button>
        <button
          onClick={() => setFilter('timetable_change')}
          className={`px-3.5 py-2 rounded-xl font-bold transition-all ${
            filter === 'timetable_change'
              ? 'bg-blue-600 text-white shadow-md shadow-blue-600/20'
              : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
          }`}
        >
          Timetable Changes
        </button>
        <button
          onClick={() => setFilter('leaves')}
          className={`px-3.5 py-2 rounded-xl font-bold transition-all ${
            filter === 'leaves'
              ? 'bg-blue-600 text-white shadow-md shadow-blue-600/20'
              : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
          }`}
        >
          Leave Updates
        </button>
        <button
          onClick={() => setFilter('substitution')}
          className={`px-3.5 py-2 rounded-xl font-bold transition-all ${
            filter === 'substitution'
              ? 'bg-blue-600 text-white shadow-md shadow-blue-600/20'
              : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
          }`}
        >
          Substitutions
        </button>
      </div>

      {/* Notifications List */}
      <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-3">
        {filteredItems.length === 0 ? (
          <div className="py-12 text-center text-slate-400">
            <Bell className="w-10 h-10 mx-auto text-slate-300 mb-2 opacity-50" />
            <p className="text-sm font-medium">No notifications in this category</p>
          </div>
        ) : (
          filteredItems.map(item => (
            <div
              key={item.id}
              className={`p-4 rounded-xl border transition-all flex items-start gap-4 ${
                !item.isRead 
                  ? 'bg-blue-50/40 border-blue-200 ring-1 ring-blue-500/10' 
                  : 'bg-white border-slate-200/80 hover:bg-slate-50/60'
              }`}
            >
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 font-bold ${
                item.category === 'timetable_change'
                  ? 'bg-emerald-50 text-emerald-600 border border-emerald-200'
                  : item.category === 'leaves'
                  ? 'bg-amber-50 text-amber-600 border border-amber-200'
                  : item.category === 'substitution'
                  ? 'bg-indigo-50 text-indigo-600 border border-indigo-200'
                  : 'bg-blue-50 text-blue-600 border border-blue-200'
              }`}>
                {item.category === 'timetable_change' ? (
                  <Calendar className="w-5 h-5" />
                ) : item.category === 'leaves' ? (
                  <Clock className="w-5 h-5" />
                ) : item.category === 'substitution' ? (
                  <UserCheck className="w-5 h-5" />
                ) : (
                  <Bell className="w-5 h-5" />
                )}
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <h4 className="text-sm font-bold text-slate-900">{item.title}</h4>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600 border border-slate-200">
                      {item.tag}
                    </span>
                    {!item.isRead && (
                      <span className="w-2 h-2 rounded-full bg-blue-600 animate-pulse" />
                    )}
                  </div>
                  <span className="text-[11px] text-slate-400 font-medium whitespace-nowrap">
                    {item.time}
                  </span>
                </div>

                <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                  {item.description}
                </p>

                <div className="flex items-center gap-4 text-[11px] text-slate-400 mt-2 font-mono">
                  <span>{item.date}</span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Backend Live Delivery Log Section (From emailSettingsApi) */}
      {logs.length > 0 && (
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <Mail className="w-4 h-4 text-blue-600" />
              <span>Email Delivery Audit Trail</span>
            </h3>
            <span className="text-xs text-slate-400">{logs.length} logged dispatches</span>
          </div>

          <div className="divide-y divide-slate-100 text-xs">
            {logs.slice(0, 5).map(log => (
              <div key={log.id} className="py-2.5 flex items-center justify-between">
                <div>
                  <span className="font-semibold text-slate-800">{log.subject}</span>
                  <p className="text-[11px] text-slate-500 font-mono mt-0.5">{log.recipient_email}</p>
                </div>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                  log.status === 'DELIVERED' 
                    ? 'bg-emerald-100 text-emerald-700' 
                    : log.status === 'SIMULATED'
                    ? 'bg-blue-100 text-blue-700'
                    : 'bg-rose-100 text-rose-700'
                }`}>
                  {log.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
