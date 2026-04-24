document.addEventListener('DOMContentLoaded', () => {
    initNavToggle();
    initFlashMessages();
});

// ─── Mobile Navigation ──────────────────────────────

function initNavToggle() {
    const toggle = document.querySelector('.nav-toggle');
    const links = document.querySelector('.nav-links');
    if (!toggle || !links) return;

    toggle.addEventListener('click', () => {
        links.classList.toggle('open');
        toggle.classList.toggle('active');
    });

    document.addEventListener('click', (e) => {
        if (!toggle.contains(e.target) && !links.contains(e.target)) {
            links.classList.remove('open');
            toggle.classList.remove('active');
        }
    });
}

// ─── Flash Messages ─────────────────────────────────

function initFlashMessages() {
    document.querySelectorAll('.flash-close').forEach(btn => {
        btn.addEventListener('click', () => {
            btn.closest('.flash-message').remove();
        });
    });

    setTimeout(() => {
        document.querySelectorAll('.flash-message').forEach(msg => msg.remove());
    }, 5000);
}

function showFlash(message, type = 'success') {
    let container = document.querySelector('.flash-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'flash-container';
        document.body.appendChild(container);
    }

    const flash = document.createElement('div');
    flash.className = `flash-message ${type}`;
    flash.innerHTML = `
        <span>${message}</span>
        <button class="flash-close" onclick="this.closest('.flash-message').remove()">&times;</button>
    `;
    container.appendChild(flash);

    setTimeout(() => flash.remove(), 5000);
}

// ─── API Helper ─────────────────────────────────────

async function apiFetch(url, options = {}) {
    const defaults = {
        headers: { 'Content-Type': 'application/json' },
    };
    const config = { ...defaults, ...options };

    try {
        const res = await fetch(url, config);
        const data = await res.json();

        if (!res.ok) {
            const errMsg = Array.isArray(data.error) ? data.error.join(' ') : (data.error || 'Something went wrong.');
            throw new Error(errMsg);
        }

        return data;
    } catch (err) {
        showFlash(err.message, 'error');
        throw err;
    }
}

// ─── Donor List Page ────────────────────────────────

async function loadDonors() {
    const grid = document.getElementById('donors-grid');
    if (!grid) return;

    grid.innerHTML = '<div class="loading-overlay"><div class="spinner"></div><span>Loading donors...</span></div>';

    const bloodType = document.getElementById('filter-blood-type')?.value || '';
    const location = document.getElementById('filter-location')?.value || '';

    const params = new URLSearchParams();
    if (bloodType) params.set('blood_type', bloodType);
    if (location) params.set('location', location);

    try {
        const donors = await apiFetch(`/api/donors?${params}`);

        if (donors.length === 0) {
            grid.innerHTML = `
                <div class="empty-state" style="grid-column: 1 / -1;">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z"/>
                    </svg>
                    <h3>No donors found</h3>
                    <p>Try adjusting your filters</p>
                </div>`;
            return;
        }

        grid.innerHTML = donors.map(d => createDonorCard(d)).join('');
    } catch (err) {
        grid.innerHTML = '<div class="empty-state"><h3>Failed to load donors</h3></div>';
    }
}

function createDonorCard(donor) {
    const initials = (donor.full_name || donor.username).split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2);
    const availClass = donor.is_available ? 'available' : 'unavailable';
    const availText = donor.is_available ? 'Available' : 'Unavailable';

    return `
    <div class="donor-card">
        <div class="donor-card-header">
            <div class="blood-type-badge">${donor.blood_type || '?'}</div>
            <div>
                <div class="donor-name">${donor.full_name || donor.username}</div>
                <div class="donor-location">${donor.location || 'Unknown'}</div>
            </div>
            <span class="availability-badge ${availClass}" style="margin-left:auto">
                <span class="dot"></span> ${availText}
            </span>
        </div>
        <div class="donor-card-details">
            <div>
                <div class="detail-label">Age</div>
                <div class="detail-value">${donor.age || '—'}</div>
            </div>
            <div>
                <div class="detail-label">Phone</div>
                <div class="detail-value">${donor.phone || '—'}</div>
            </div>
            <div>
                <div class="detail-label">Blood Type</div>
                <div class="detail-value">${donor.blood_type || '—'}</div>
            </div>
            <div>
                <div class="detail-label">Joined</div>
                <div class="detail-value">${donor.created_at || '—'}</div>
            </div>
        </div>
    </div>`;
}

// ─── Blood Requests Page ────────────────────────────

async function loadRequests() {
    const grid = document.getElementById('requests-grid');
    if (!grid) return;

    grid.innerHTML = '<div class="loading-overlay"><div class="spinner"></div><span>Loading requests...</span></div>';

    try {
        const requests = await apiFetch('/api/requests?status=active');

        if (requests.length === 0) {
            grid.innerHTML = `
                <div class="empty-state" style="grid-column: 1 / -1;">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                    </svg>
                    <h3>No active requests</h3>
                    <p>All blood requests have been fulfilled</p>
                </div>`;
            return;
        }

        grid.innerHTML = requests.map(r => createRequestCard(r)).join('');
    } catch (err) {
        grid.innerHTML = '<div class="empty-state"><h3>Failed to load requests</h3></div>';
    }
}

function createRequestCard(req) {
    return `
    <div class="request-card">
        <div class="request-card-header">
            <div>
                <h3>${req.patient_name}</h3>
                <span class="urgency-badge ${req.urgency}">${req.urgency}</span>
            </div>
            <div class="blood-type-badge">${req.blood_type}</div>
        </div>
        <div class="request-card-details">
            <p><strong>Hospital:</strong> ${req.hospital}</p>
            <p><strong>Location:</strong> ${req.location}</p>
            <p><strong>Units needed:</strong> ${req.units_needed}</p>
            <p><strong>Contact:</strong> ${req.contact_phone}</p>
            ${req.notes ? `<p><strong>Notes:</strong> ${req.notes}</p>` : ''}
            <p style="color: var(--gray-400); font-size: 0.8rem;">Posted ${req.created_at}</p>
        </div>
        <div class="request-card-actions">
            <button class="btn btn-outline btn-sm" onclick="viewMatches(${req.id})">View Matches</button>
            <button class="btn btn-primary btn-sm" onclick="volunteerDonate(${req.id})">Volunteer</button>
        </div>
    </div>`;
}

function openNewRequestModal() {
    document.getElementById('request-modal').classList.add('active');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('active');
}

async function submitRequest(e) {
    e.preventDefault();
    const form = e.target;
    const btn = form.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.innerHTML = '<div class="spinner" style="width:18px;height:18px;border-width:2px;"></div> Submitting...';

    const data = {
        patient_name: form.patient_name.value,
        blood_type: form.blood_type.value,
        units_needed: form.units_needed.value,
        hospital: form.hospital.value,
        location: form.location.value,
        urgency: form.urgency.value,
        contact_phone: form.contact_phone.value,
        contact_email: form.contact_email.value,
        notes: form.notes.value,
    };

    try {
        await apiFetch('/api/requests', { method: 'POST', body: JSON.stringify(data) });
        showFlash('Blood request created successfully!', 'success');
        closeModal('request-modal');
        form.reset();
        loadRequests();
    } catch (err) {
        // error already shown by apiFetch
    } finally {
        btn.disabled = false;
        btn.innerHTML = 'Submit Request';
    }
}

async function viewMatches(requestId) {
    const modal = document.getElementById('matches-modal');
    const list = document.getElementById('matches-list');
    modal.classList.add('active');
    list.innerHTML = '<div class="loading-overlay"><div class="spinner"></div><span>Finding matches...</span></div>';

    try {
        const donors = await apiFetch(`/api/requests/${requestId}/match`);
        if (donors.length === 0) {
            list.innerHTML = '<div class="empty-state"><h3>No matching donors found</h3><p>No available donors with compatible blood type.</p></div>';
            return;
        }

        list.innerHTML = donors.map(d => `
            <div class="match-item">
                <div class="blood-type-badge sm">${d.blood_type}</div>
                <div class="match-info">
                    <div class="match-name">${d.full_name || d.username}</div>
                    <div class="match-location">${d.location || 'Unknown'} &bull; ${d.phone || 'No phone'}</div>
                </div>
                <span class="availability-badge available"><span class="dot"></span> Available</span>
            </div>
        `).join('');
    } catch (err) {
        list.innerHTML = '<div class="empty-state"><h3>Failed to load matches</h3></div>';
    }
}

async function volunteerDonate(requestId) {
    if (!confirm('Are you sure you want to volunteer for this blood donation?')) return;

    try {
        await apiFetch(`/api/requests/${requestId}/fulfill`, { method: 'POST' });
        showFlash('Thank you for volunteering! Your donation has been recorded.', 'success');
        loadRequests();
    } catch (err) {
        // error already shown
    }
}

// ─── Availability Toggle ────────────────────────────

async function toggleAvailability() {
    try {
        const data = await apiFetch('/api/toggle-availability', { method: 'POST' });
        const badge = document.getElementById('availability-status');
        if (badge) {
            const isAvail = data.is_available;
            badge.className = `availability-badge ${isAvail ? 'available' : 'unavailable'}`;
            badge.innerHTML = `<span class="dot"></span> ${isAvail ? 'Available' : 'Unavailable'}`;
        }
        showFlash(`Status updated to ${data.is_available ? 'Available' : 'Unavailable'}`, 'success');
    } catch (err) {
        // error already shown
    }
}

// ─── Admin Panel ────────────────────────────────────

function switchAdminTab(tab) {
    document.querySelectorAll('.admin-tabs button').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`tab-${tab}`).classList.add('active');

    if (tab === 'users') loadAdminUsers();
    if (tab === 'requests') loadAdminRequests();
    if (tab === 'stats') loadAdminStats();
}

async function loadAdminStats() {
    try {
        const stats = await apiFetch('/api/admin/stats');
        document.getElementById('admin-stats-content').innerHTML = `
            <div class="stats-bar">
                <div class="stat-card">
                    <span class="stat-number">${stats.total_users}</span>
                    <span class="stat-label">Total Users</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">${stats.total_donors}</span>
                    <span class="stat-label">Donors</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">${stats.active_requests}</span>
                    <span class="stat-label">Active Requests</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">${stats.total_donations}</span>
                    <span class="stat-label">Donations Made</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">${stats.fulfilled_requests}</span>
                    <span class="stat-label">Fulfilled</span>
                </div>
            </div>`;
    } catch (err) {
        // error shown
    }
}

async function loadAdminUsers() {
    const container = document.getElementById('admin-users-table');
    container.innerHTML = '<div class="loading-overlay"><div class="spinner"></div><span>Loading...</span></div>';

    try {
        const users = await apiFetch('/api/admin/users');
        container.innerHTML = `
            <div class="table-wrapper">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Username</th>
                            <th>Full Name</th>
                            <th>Email</th>
                            <th>Blood Type</th>
                            <th>Location</th>
                            <th>Role</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${users.map(u => `
                            <tr>
                                <td>${u.id}</td>
                                <td>${u.username}</td>
                                <td>${u.full_name || '—'}</td>
                                <td>${u.email}</td>
                                <td><span class="blood-type-badge sm">${u.blood_type || '?'}</span></td>
                                <td>${u.location || '—'}</td>
                                <td><span class="role-badge ${u.role}">${u.role}</span></td>
                                <td>
                                    ${u.role !== 'admin' ? `<button class="btn btn-danger btn-sm" onclick="deleteUser(${u.id}, '${u.username}')">Delete</button>` : '—'}
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>`;
    } catch (err) {
        container.innerHTML = '<div class="empty-state"><h3>Failed to load users</h3></div>';
    }
}

async function loadAdminRequests() {
    const container = document.getElementById('admin-requests-table');
    container.innerHTML = '<div class="loading-overlay"><div class="spinner"></div><span>Loading...</span></div>';

    try {
        const requests = await apiFetch('/api/requests?status=all');
        container.innerHTML = `
            <div class="table-wrapper">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Patient</th>
                            <th>Blood Type</th>
                            <th>Hospital</th>
                            <th>Urgency</th>
                            <th>Status</th>
                            <th>Date</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${requests.map(r => `
                            <tr>
                                <td>${r.id}</td>
                                <td>${r.patient_name}</td>
                                <td><span class="blood-type-badge sm">${r.blood_type}</span></td>
                                <td>${r.hospital}</td>
                                <td><span class="urgency-badge ${r.urgency}">${r.urgency}</span></td>
                                <td>${r.status}</td>
                                <td>${r.created_at}</td>
                                <td><button class="btn btn-danger btn-sm" onclick="deleteRequest(${r.id})">Delete</button></td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>`;
    } catch (err) {
        container.innerHTML = '<div class="empty-state"><h3>Failed to load requests</h3></div>';
    }
}

async function deleteUser(id, username) {
    if (!confirm(`Delete user "${username}"? This will remove all their data.`)) return;
    try {
        await apiFetch(`/api/admin/users/${id}`, { method: 'DELETE' });
        showFlash(`User ${username} deleted.`, 'success');
        loadAdminUsers();
    } catch (err) { /* shown */ }
}

async function deleteRequest(id) {
    if (!confirm('Delete this blood request?')) return;
    try {
        await apiFetch(`/api/admin/requests/${id}`, { method: 'DELETE' });
        showFlash('Request deleted.', 'success');
        loadAdminRequests();
    } catch (err) { /* shown */ }
}
