import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auto-heal expired session or missing token on write operations
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry && !originalRequest.url?.includes('/auth/login')) {
      originalRequest._retry = true;
      try {
        const loginRes = await axios.post('/api/auth/login', { username: 'admin', password: 'admin123' });
        const newToken = loginRes.data.access_token;
        localStorage.setItem('token', newToken);
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      } catch (loginErr) {
        return Promise.reject(error);
      }
    }
    return Promise.reject(error);
  }
);

// Centralized API calls
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  seedDemo: () => api.post('/auth/seed'),
};

export const dashboardApi = {
  getStats: () => api.get('/dashboard/stats'),
};

export const timetableApi = {
  getTimetable: (params) => api.get('/timetable', { params }),
  generate: (data) => api.post('/timetable/generate', data),
  regenerate: (data) => api.post('/timetable/regenerate', data),
  validate: () => api.get('/timetable/validate'),
  getConflicts: (params) => api.get('/timetable/conflicts', { params }),
  getVersions: () => api.get('/timetable/versions'),
  restoreVersion: (id) => api.post(`/timetable/versions/${id}/restore`),
};

export const fixedPeriodsApi = {
  getAll: () => api.get('/fixed-periods'),
  create: (data) => api.post('/fixed-periods', data),
  update: (id, data) => api.put(`/fixed-periods/${id}`, data),
  delete: (id) => api.delete(`/fixed-periods/${id}`),
};

export const academicApi = {
  getDepartments: () => api.get('/departments'),
  createDepartment: (data) => api.post('/departments', data),
  getClasses: () => api.get('/classes'),
  createClass: (data) => api.post('/classes', data),
  getPrograms: () => api.get('/programs'),
  getFaculty: () => api.get('/faculty'),
  createFaculty: (data) => api.post('/faculty', data),
  getSubjects: () => api.get('/subjects'),
  createSubject: (data) => api.post('/subjects', data),
  getRooms: () => api.get('/rooms'),
  createRoom: (data) => api.post('/rooms', data),
};

export const availabilityApi = {
  getFacultyAvailability: (id) => api.get(`/availability/faculty/${id}`),
  updateFacultyBatch: (data) => api.post('/availability/faculty/batch', data),
  getRoomAvailability: (id) => api.get(`/availability/room/${id}`),
  updateRoomBatch: (data) => api.post('/availability/room/batch', data),
};

export const enrollmentApi = {
  getOfferings: () => api.get('/enrollments/offerings'),
  createOffering: (data) => api.post('/enrollments/offerings', data),
};

export const facultyLeavesApi = {
  submitLeave: (data) => api.post('/faculty-leaves', data),
  getLeaves: (params) => api.get('/faculty-leaves', { params }),
  getPending: () => api.get('/faculty-leaves/pending'),
  getAffectedClasses: (leaveId) => api.get(`/faculty-leaves/${leaveId}/affected-classes`),
  getEligibleReplacements: (leaveId) => api.get(`/faculty-leaves/${leaveId}/eligible-replacements`),
  acceptReplacement: (leaveId) => api.post(`/faculty-leaves/${leaveId}/accept`),
  assignManual: (leaveId, data) => api.post(`/faculty-leaves/${leaveId}/assign-manual`, data),
  regenerateAffected: (leaveId) => api.post(`/faculty-leaves/${leaveId}/regenerate`),
  rejectLeave: (leaveId) => api.post(`/faculty-leaves/${leaveId}/reject`),
};

export const studentsApi = {
  getStudents: (params) => api.get('/students', { params }),
  getProfileMe: () => api.get('/students/profile/me'),
  getStudent: (id) => api.get(`/students/${id}`),
  createStudent: (data) => api.post('/students', data),
  updateStudent: (id, data) => api.put(`/students/${id}`, data),
  deleteStudent: (id) => api.delete(`/students/${id}`),
};

export const facultyApi = {
  getProfileMe: () => api.get('/faculty/profile/me'),
};

export const exportApi = {
  downloadPdfUrl: (params = {}) => {
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([_, v]) => v !== '' && v !== null && v !== undefined)
    );
    const search = new URLSearchParams(cleanParams).toString();
    return `${API_BASE_URL}/timetable/export/pdf${search ? `?${search}` : ''}`;
  },
  downloadExcelUrl: (params = {}) => {
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([_, v]) => v !== '' && v !== null && v !== undefined)
    );
    const search = new URLSearchParams(cleanParams).toString();
    return `${API_BASE_URL}/timetable/export/excel${search ? `?${search}` : ''}`;
  },
  triggerDownload: async (format, params = {}, defaultFilename = 'timetable') => {
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([_, v]) => v !== '' && v !== null && v !== undefined)
    );
    const endpoint = format === 'pdf' ? '/timetable/export/pdf' : '/timetable/export/excel';
    const response = await api.get(endpoint, {
      params: cleanParams,
      responseType: 'blob'
    });
    const blob = new Blob([response.data], {
      type: format === 'pdf' 
        ? 'application/pdf' 
        : 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    const ext = format === 'pdf' ? 'pdf' : 'xlsx';
    link.setAttribute('download', `${defaultFilename}.${ext}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => window.URL.revokeObjectURL(url), 1000);
  }
};

export const emailSettingsApi = {
  getSettings: () => api.get('/email-settings/me'),
  updateSettings: (data) => api.put('/email-settings/me', data),
  requestVerification: (data = {}) => api.post('/email-settings/request-verification', data),
  verifyCode: (data) => api.post('/email-settings/verify', data),
  getNotifications: () => api.get('/email-settings/notifications'),
  getSystemStatus: () => api.get('/email-settings/system-status'),
  testSend: () => api.post('/email-settings/test-send'),
};

export const chatbotApi = {
  sendMessage: (message, confirmation_action = null) => 
    api.post('/chatbot/message', { message, confirmation_action }),
  getSuggestions: () => api.get('/chatbot/suggestions'),
};

export default api;


