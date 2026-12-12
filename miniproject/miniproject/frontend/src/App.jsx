import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { TimetableView } from './pages/TimetableView';
import { TimetableGenerator } from './pages/TimetableGenerator';
import { FixedPeriodsPage } from './pages/FixedPeriodsPage';
import { MultidisciplinaryCourses } from './pages/MultidisciplinaryCourses';
import { FacultyAvailabilityPage } from './pages/FacultyAvailabilityPage';
import { ConflictAnalysisPage } from './pages/ConflictAnalysisPage';
import { VersionHistoryPage } from './pages/VersionHistoryPage';
import { ReportsExportPage } from './pages/ReportsExportPage';
import { DepartmentsPage } from './pages/DepartmentsPage';
import { ClassesPage } from './pages/ClassesPage';
import { FacultyPage } from './pages/FacultyPage';
import { StudentsPage } from './pages/StudentsPage';
import { SubjectsPage } from './pages/SubjectsPage';
import { RoomsPage } from './pages/RoomsPage';
import { FacultyDashboard } from './pages/FacultyDashboard';
import { StudentDashboard } from './pages/StudentDashboard';
import { LoginPage } from './pages/LoginPage';
import { TodayTimetablePage } from './pages/TodayTimetablePage';
import { NotificationsPage } from './pages/NotificationsPage';
import { DownloadsPage } from './pages/DownloadsPage';
import { ProfilePage } from './pages/ProfilePage';

// Role Guard Component
function AdminOnlyRoute({ children }) {
  const { user, activeRole } = useAuth();
  const role = user?.role || activeRole;
  if (role !== 'admin') {
    return <Navigate to="/" replace />;
  }
  return children;
}

function AppRoutes() {
  const { user, activeRole, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-blue-400 font-mono text-sm">
        Initializing NEP 2020 AI Timetable System...
      </div>
    );
  }

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route path="/" element={user ? <Layout /> : <Navigate to="/login" replace />}>
        {/* Main Dashboard (Auto-detects Admin / Faculty / Student) */}
        <Route index element={<Dashboard />} />

        {/* Dedicated Portals */}
        <Route path="faculty-dashboard" element={<FacultyDashboard />} />
        <Route path="student-dashboard" element={<StudentDashboard />} />

        {/* Individual Interactive Pages for All Options */}
        <Route path="my-timetable" element={<TimetableView />} />
        <Route path="today-timetable" element={<TodayTimetablePage />} />
        <Route path="mark-availability" element={<FacultyAvailabilityPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="downloads" element={<DownloadsPage />} />
        <Route path="profile" element={<ProfilePage />} />

        {/* Admin Management Pages (Protected by AdminOnlyRoute) */}
        <Route path="timetable" element={<TimetableView />} />
        <Route path="generate" element={<AdminOnlyRoute><TimetableGenerator /></AdminOnlyRoute>} />
        <Route path="fixed-periods" element={<AdminOnlyRoute><FixedPeriodsPage /></AdminOnlyRoute>} />
        <Route path="multidisciplinary" element={<AdminOnlyRoute><MultidisciplinaryCourses /></AdminOnlyRoute>} />
        <Route path="availability" element={<AdminOnlyRoute><FacultyAvailabilityPage /></AdminOnlyRoute>} />
        <Route path="conflicts" element={<AdminOnlyRoute><ConflictAnalysisPage /></AdminOnlyRoute>} />
        <Route path="versions" element={<AdminOnlyRoute><VersionHistoryPage /></AdminOnlyRoute>} />
        <Route path="reports" element={<AdminOnlyRoute><ReportsExportPage /></AdminOnlyRoute>} />
        <Route path="departments" element={<AdminOnlyRoute><DepartmentsPage /></AdminOnlyRoute>} />
        <Route path="classes" element={<AdminOnlyRoute><ClassesPage /></AdminOnlyRoute>} />
        <Route path="faculty" element={<AdminOnlyRoute><FacultyPage /></AdminOnlyRoute>} />
        <Route path="students" element={<AdminOnlyRoute><StudentsPage /></AdminOnlyRoute>} />
        <Route path="subjects" element={<AdminOnlyRoute><SubjectsPage /></AdminOnlyRoute>} />
        <Route path="rooms" element={<AdminOnlyRoute><RoomsPage /></AdminOnlyRoute>} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProvider>
  );
}
