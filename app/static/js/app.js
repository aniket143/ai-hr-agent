const API = '';

// Navigation
function showSection(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.getElementById(`section-${section}`).classList.add('active');
    document.querySelector(`[data-section="${section}"]`).classList.add('active');

    const titles = {
        dashboard: 'Dashboard',
        employees: 'Employees',
        leave: 'Leave Management',
        recruitment: 'Recruitment',
        attendance: 'Attendance',
        reviews: 'Performance Reviews',
        chat: 'AI HR Assistant'
    };
    document.getElementById('page-title').textContent = titles[section] || section;

    switch(section) {
        case 'dashboard': loadDashboard(); break;
        case 'employees': loadEmployees(); break;
        case 'leave': loadLeaveRequests(); break;
        case 'recruitment': loadJobs(); loadApplicants(); break;
        case 'attendance': loadAttendance(); break;
        case 'reviews': loadReviews(); break;
    }
}

// Toast notifications
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// Modal controls
function openModal(id) {
    document.getElementById(id).classList.add('active');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('active');
}

// API helpers
async function apiGet(url) {
    const res = await fetch(API + url);
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    return res.json();
}

async function apiPost(url, data) {
    const res = await fetch(API + url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `API error: ${res.status}`);
    }
    return res.json();
}

async function apiPut(url, data) {
    const res = await fetch(API + url, {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `API error: ${res.status}`);
    }
    return res.json();
}

async function apiDelete(url) {
    const res = await fetch(API + url, {method: 'DELETE'});
    if (!res.ok) throw new Error(`API error: ${res.status}`);
}

// Badge helper
function statusBadge(status) {
    const classes = {
        active: 'badge-active', approved: 'badge-active', hired: 'badge-active',
        pending: 'badge-pending', screening: 'badge-pending', interview: 'badge-pending',
        received: 'badge-pending', draft: 'badge-pending', probation: 'badge-pending',
        rejected: 'badge-rejected', terminated: 'badge-rejected', cancelled: 'badge-rejected',
        open: 'badge-open', offer: 'badge-open',
        closed: 'badge-closed', filled: 'badge-closed', on_hold: 'badge-closed',
        on_leave: 'badge-pending'
    };
    return `<span class="badge ${classes[status] || 'badge-closed'}">${status}</span>`;
}

// Dashboard
async function loadDashboard() {
    try {
        const [employees, leaves, jobs, reviews] = await Promise.all([
            apiGet('/api/employees/').catch(() => []),
            apiGet('/api/leave/requests?status=pending').catch(() => []),
            apiGet('/api/recruitment/jobs?status=open').catch(() => []),
            apiGet('/api/reviews/?').catch(() => [])
        ]);

        document.getElementById('stat-employees').textContent = employees.length;
        document.getElementById('stat-leave').textContent = leaves.length;
        document.getElementById('stat-jobs').textContent = jobs.length;
        document.getElementById('stat-reviews').textContent = reviews.filter(r => r.status === 'draft').length;

        const tbody = document.getElementById('dashboard-employees');
        tbody.innerHTML = employees.slice(0, 5).map(e => `
            <tr>
                <td>${e.first_name} ${e.last_name}</td>
                <td>${e.department}</td>
                <td>${e.position}</td>
                <td>${statusBadge(e.status)}</td>
            </tr>
        `).join('') || '<tr><td colspan="4" class="empty-state">No employees yet</td></tr>';
    } catch (err) {
        console.error('Dashboard load error:', err);
    }
}

// Employees
async function loadEmployees() {
    try {
        const dept = document.getElementById('filter-department').value;
        const url = dept ? `/api/employees/?department=${dept}` : '/api/employees/';
        const employees = await apiGet(url);
        const tbody = document.getElementById('employees-table');
        tbody.innerHTML = employees.map(e => `
            <tr>
                <td>${e.employee_id}</td>
                <td>${e.first_name} ${e.last_name}</td>
                <td>${e.email}</td>
                <td>${e.department}</td>
                <td>${e.position}</td>
                <td>${statusBadge(e.status)}</td>
                <td>
                    <button class="btn btn-danger btn-sm" onclick="deleteEmployee(${e.id})">Delete</button>
                </td>
            </tr>
        `).join('') || '<tr><td colspan="7" class="empty-state">No employees found</td></tr>';
    } catch (err) {
        showToast('Failed to load employees', 'error');
    }
}

async function createEmployee() {
    try {
        await apiPost('/api/employees/', {
            employee_id: document.getElementById('emp-id').value,
            first_name: document.getElementById('emp-fname').value,
            last_name: document.getElementById('emp-lname').value,
            email: document.getElementById('emp-email').value,
            phone: document.getElementById('emp-phone').value || null,
            department: document.getElementById('emp-dept').value,
            position: document.getElementById('emp-position').value,
            salary: parseFloat(document.getElementById('emp-salary').value),
            hire_date: document.getElementById('emp-hire-date').value
        });
        closeModal('employee-modal');
        showToast('Employee added successfully');
        loadEmployees();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteEmployee(id) {
    if (!confirm('Are you sure you want to delete this employee?')) return;
    try {
        await apiDelete(`/api/employees/${id}`);
        showToast('Employee deleted');
        loadEmployees();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Leave
async function loadLeaveRequests() {
    try {
        const leaves = await apiGet('/api/leave/requests');
        const tbody = document.getElementById('leave-table');
        tbody.innerHTML = leaves.map(l => `
            <tr>
                <td>${l.employee_id}</td>
                <td>${l.leave_type}</td>
                <td>${l.start_date}</td>
                <td>${l.end_date}</td>
                <td>${l.reason || '-'}</td>
                <td>${statusBadge(l.status)}</td>
                <td>
                    ${l.status === 'pending' ? `
                        <button class="btn btn-success btn-sm" onclick="updateLeave(${l.id}, 'approved')">Approve</button>
                        <button class="btn btn-danger btn-sm" onclick="updateLeave(${l.id}, 'rejected')">Reject</button>
                    ` : ''}
                </td>
            </tr>
        `).join('') || '<tr><td colspan="7" class="empty-state">No leave requests</td></tr>';
    } catch (err) {
        showToast('Failed to load leave requests', 'error');
    }
}

async function createLeaveRequest() {
    try {
        await apiPost('/api/leave/requests', {
            employee_id: parseInt(document.getElementById('leave-emp-id').value),
            leave_type: document.getElementById('leave-type').value,
            start_date: document.getElementById('leave-start').value,
            end_date: document.getElementById('leave-end').value,
            reason: document.getElementById('leave-reason').value || null
        });
        closeModal('leave-modal');
        showToast('Leave request submitted');
        loadLeaveRequests();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function updateLeave(id, status) {
    try {
        await apiPut(`/api/leave/requests/${id}`, {status});
        showToast(`Leave request ${status}`);
        loadLeaveRequests();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Recruitment
async function loadJobs() {
    try {
        const jobs = await apiGet('/api/recruitment/jobs');
        const tbody = document.getElementById('jobs-table');
        tbody.innerHTML = jobs.map(j => `
            <tr>
                <td>${j.title}</td>
                <td>${j.department}</td>
                <td>${j.location}</td>
                <td>${j.salary_min && j.salary_max ? `$${j.salary_min.toLocaleString()} - $${j.salary_max.toLocaleString()}` : 'N/A'}</td>
                <td>${statusBadge(j.status)}</td>
            </tr>
        `).join('') || '<tr><td colspan="5" class="empty-state">No job postings</td></tr>';
    } catch (err) {
        showToast('Failed to load jobs', 'error');
    }
}

async function loadApplicants() {
    try {
        const applicants = await apiGet('/api/recruitment/applicants');
        const tbody = document.getElementById('applicants-table');
        tbody.innerHTML = applicants.map(a => `
            <tr>
                <td>${a.first_name} ${a.last_name}</td>
                <td>${a.email}</td>
                <td>Job #${a.job_id}</td>
                <td>${statusBadge(a.status)}</td>
                <td>${a.ai_score !== null ? `${a.ai_score}/100` : '-'}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="screenApplicant(${a.id})">AI Screen</button>
                </td>
            </tr>
        `).join('') || '<tr><td colspan="6" class="empty-state">No applicants</td></tr>';
    } catch (err) {
        showToast('Failed to load applicants', 'error');
    }
}

async function createJobPosting() {
    try {
        await apiPost('/api/recruitment/jobs', {
            title: document.getElementById('job-title').value,
            department: document.getElementById('job-dept').value,
            description: document.getElementById('job-desc').value,
            requirements: document.getElementById('job-req').value,
            salary_min: parseFloat(document.getElementById('job-salary-min').value) || null,
            salary_max: parseFloat(document.getElementById('job-salary-max').value) || null,
            location: document.getElementById('job-location').value
        });
        closeModal('job-modal');
        showToast('Job posted successfully');
        loadJobs();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function createApplicant() {
    try {
        await apiPost('/api/recruitment/applicants', {
            job_id: parseInt(document.getElementById('app-job-id').value),
            first_name: document.getElementById('app-fname').value,
            last_name: document.getElementById('app-lname').value,
            email: document.getElementById('app-email').value,
            phone: document.getElementById('app-phone').value || null,
            resume_text: document.getElementById('app-resume').value || null,
            cover_letter: document.getElementById('app-cover').value || null
        });
        closeModal('applicant-modal');
        showToast('Applicant added');
        loadApplicants();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function screenApplicant(id) {
    try {
        showToast('Screening resume with AI...', 'info');
        const result = await apiPost(`/api/recruitment/applicants/${id}/screen`, {});
        showToast(`AI Score: ${result.screening_result.score}/100 - ${result.screening_result.recommendation || 'Done'}`);
        loadApplicants();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Attendance
async function loadAttendance() {
    try {
        const records = await apiGet('/api/attendance/');
        const tbody = document.getElementById('attendance-table');
        tbody.innerHTML = records.map(a => `
            <tr>
                <td>${a.employee_id}</td>
                <td>${a.date}</td>
                <td>${a.clock_in ? new Date(a.clock_in).toLocaleTimeString() : '-'}</td>
                <td>${a.clock_out ? new Date(a.clock_out).toLocaleTimeString() : '-'}</td>
                <td>${a.hours_worked ? `${a.hours_worked}h` : '-'}</td>
                <td>${statusBadge(a.status)}</td>
                <td>
                    ${!a.clock_out && a.clock_in ? `
                        <button class="btn btn-danger btn-sm" onclick="clockOut(${a.id})">Clock Out</button>
                    ` : ''}
                </td>
            </tr>
        `).join('') || '<tr><td colspan="7" class="empty-state">No attendance records</td></tr>';
    } catch (err) {
        showToast('Failed to load attendance', 'error');
    }
}

async function clockIn() {
    try {
        const empId = document.getElementById('clockin-emp-id').value;
        await apiPost(`/api/attendance/clock-in?employee_id=${empId}`, {});
        closeModal('clockin-modal');
        showToast('Clocked in successfully');
        loadAttendance();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function clockOut(id) {
    try {
        await apiPut(`/api/attendance/clock-out/${id}`, {});
        showToast('Clocked out successfully');
        loadAttendance();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Reviews
async function loadReviews() {
    try {
        const reviews = await apiGet('/api/reviews/');
        const tbody = document.getElementById('reviews-table');
        tbody.innerHTML = reviews.map(r => `
            <tr>
                <td>${r.employee_id}</td>
                <td>${r.period}</td>
                <td>${r.year}</td>
                <td>${'★'.repeat(Math.round(r.overall_rating))}${'☆'.repeat(5-Math.round(r.overall_rating))} (${r.overall_rating})</td>
                <td>${statusBadge(r.status)}</td>
                <td>
                    <button class="btn btn-primary btn-sm" onclick="generateAISummary(${r.id})">AI Summary</button>
                </td>
            </tr>
        `).join('') || '<tr><td colspan="6" class="empty-state">No reviews</td></tr>';
    } catch (err) {
        showToast('Failed to load reviews', 'error');
    }
}

async function createReview() {
    try {
        await apiPost('/api/reviews/', {
            employee_id: parseInt(document.getElementById('rev-emp-id').value),
            reviewer_id: parseInt(document.getElementById('rev-reviewer-id').value),
            period: document.getElementById('rev-period').value,
            year: parseInt(document.getElementById('rev-year').value),
            overall_rating: parseFloat(document.getElementById('rev-rating').value),
            strengths: document.getElementById('rev-strengths').value || null,
            improvements: document.getElementById('rev-improvements').value || null,
            goals: document.getElementById('rev-goals').value || null,
            comments: document.getElementById('rev-comments').value || null
        });
        closeModal('review-modal');
        showToast('Review submitted');
        loadReviews();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function generateAISummary(id) {
    try {
        showToast('Generating AI summary...', 'info');
        const result = await apiPost(`/api/reviews/${id}/ai-summary`, {});
        showToast('AI summary generated');
        loadReviews();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Chat
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    if (!message) return;

    addChatMessage(message, 'user');
    input.value = '';

    try {
        const result = await apiPost('/api/chat/', {message});
        addChatMessage(result.response, 'assistant');
        if (result.suggestions) {
            updateSuggestions(result.suggestions);
        }
    } catch (err) {
        addChatMessage('Sorry, I encountered an error. Please try again.', 'assistant');
    }
}

function sendSuggestion(text) {
    document.getElementById('chat-input').value = text;
    sendMessage();
}

function addChatMessage(text, role) {
    const container = document.getElementById('chat-messages');
    const avatar = role === 'assistant'
        ? '<div class="chat-avatar ai">🤖</div>'
        : '<div class="chat-avatar human">👤</div>';

    container.innerHTML += `
        <div class="chat-message ${role}">
            ${role === 'assistant' ? avatar : ''}
            <div class="chat-bubble">${text}</div>
            ${role === 'user' ? avatar : ''}
        </div>
    `;
    container.scrollTop = container.scrollHeight;
}

function updateSuggestions(suggestions) {
    const container = document.getElementById('chat-suggestions');
    container.innerHTML = suggestions.map(s =>
        `<button class="suggestion-chip" onclick="sendSuggestion('${s}')">${s}</button>`
    ).join('');
}

// Init
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('current-date').textContent = new Date().toLocaleDateString('en-US', {
        weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
    });
    loadDashboard();
});
