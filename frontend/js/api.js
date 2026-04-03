/**
 * HealthSync API Client — Handles all API calls with JWT auth
 */
const API_BASE = '/api';

class HealthSyncAPI {
    constructor() {
        this.token = localStorage.getItem('healthsync_token') || '';
        this.user = JSON.parse(localStorage.getItem('healthsync_user') || 'null');
    }

    // --- Auth helpers ---
    setAuth(token, user) {
        this.token = token;
        this.user = user;
        localStorage.setItem('healthsync_token', token);
        localStorage.setItem('healthsync_user', JSON.stringify(user));
    }

    clearAuth() {
        this.token = '';
        this.user = null;
        localStorage.removeItem('healthsync_token');
        localStorage.removeItem('healthsync_user');
    }

    isAuthenticated() {
        return !!this.token;
    }

    getUser() {
        return this.user;
    }

    // --- HTTP methods ---
    async request(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;
        const headers = { ...options.headers };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        if (!(options.body instanceof FormData)) {
            headers['Content-Type'] = 'application/json';
        }

        try {
            const response = await fetch(url, { ...options, headers });

            if (response.status === 401) {
                this.clearAuth();
                window.location.href = '/login';
                return null;
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || `HTTP ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    get(endpoint) {
        return this.request(endpoint);
    }

    post(endpoint, body) {
        return this.request(endpoint, {
            method: 'POST',
            body: body instanceof FormData ? body : JSON.stringify(body),
        });
    }

    put(endpoint, body) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(body),
        });
    }

    delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    // --- Auth API ---
    async register(data) {
        const res = await this.post('/auth/register', data);
        if (res) this.setAuth(res.access_token, res.user);
        return res;
    }

    async login(email, password) {
        const res = await this.post('/auth/login', { email, password });
        if (res) this.setAuth(res.access_token, res.user);
        return res;
    }

    logout() {
        this.clearAuth();
        window.location.href = '/';
    }

    getProfile() { return this.get('/auth/profile'); }
    updateProfile(data) { return this.put('/auth/profile', data); }

    // --- Health Tips & Alerts ---
    getEnvironment() { return this.get('/health/environment'); }
    getHealthTips() { return this.get('/health/tips'); }
    getHealthAlerts() { return this.get('/health/alerts'); }
    markAlertRead(id) { return this.put(`/health/alerts/${id}/read`, {}); }

    // --- Telemedicine ---
    getDoctors(specialization = '', search = '') {
        let q = '/doctors?';
        if (specialization) q += `specialization=${encodeURIComponent(specialization)}&`;
        if (search) q += `search=${encodeURIComponent(search)}`;
        return this.get(q);
    }
    getDoctor(id) { return this.get(`/doctors/${id}`); }
    createConsultation(doctorId, appointmentId, reason) {
        return this.post('/consultations', { doctor_id: doctorId, appointment_id: appointmentId, reason: reason });
    }
    getConsultations() { return this.get('/consultations'); }
    getConsultation(id) { return this.get(`/consultations/${id}`); }
    updateConsultation(id, data) { return this.put(`/consultations/${id}`, data); }
    getPrescription(consultId) { return this.get(`/consultations/${consultId}/prescription`); }
    addPrescription(data) { return this.post('/prescriptions', data); }

    // --- Cycle Tracking ---
    logCycle(data) { return this.post('/cycles', data); }
    getCycles() { return this.get('/cycles'); }
    getCyclePredictions() { return this.get('/cycles/predictions'); }
    getCycleAnalysis() { return this.get('/cycles/analysis'); }
    getCycleReminders() { return this.get('/cycles/reminders'); }

    // --- Chatbot ---
    sendMessage(message) { return this.post('/chatbot/message', { message }); }
    uploadImage(formData) { return this.post('/chatbot/image', formData); }
    getChatHistory() { return this.get('/chatbot/history'); }

    // --- Reports ---
    uploadReport(formData) { return this.post('/reports/upload', formData); }
    getReports() { return this.get('/reports'); }
    getReport(id) { return this.get(`/reports/${id}`); }
    getReportTrends() { return this.get('/reports/analysis/trends'); }
    getReportPredictions() { return this.get('/reports/analysis/predictions'); }

    // --- Appointments ---
    scheduleAppointment(data) { return this.post('/appointments', data); }
    getAppointments(status = '') {
        return this.get(`/appointments${status ? '?status=' + status : ''}`);
    }
    updateAppointment(id, data) { return this.put(`/appointments/${id}`, data); }
    cancelAppointment(id) { return this.delete(`/appointments/${id}`); }
    getAppointmentReminders() { return this.get('/appointments/reminders'); }
    getNotifications() { return this.get('/appointments/notifications'); }
    markNotificationRead(id) { return this.put(`/appointments/notifications/${id}/read`, {}); }
}

// Global API instance
const api = new HealthSyncAPI();

// --- Utility Functions ---
function showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
    toast.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100px)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function requireAuth() {
    if (!api.isAuthenticated()) {
        window.location.href = '/login';
        return false;
    }
    return true;
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function timeAgo(dateStr) {
    const now = new Date();
    const past = new Date(dateStr);
    const seconds = Math.floor((now - past) / 1000);
    if (seconds < 60) return 'just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    return `${Math.floor(seconds / 86400)}d ago`;
}

function escapeHtml(text) {
    const d = document.createElement('div');
    d.textContent = text;
    return d.innerHTML;
}
