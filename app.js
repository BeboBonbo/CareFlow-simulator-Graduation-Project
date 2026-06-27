// app.js - Core logic for CareFlow Simulator

// Initialize mock database
function initDb() {
  if (!localStorage.getItem('users')) {
    const defaultUsers = [
      { id: '1', firstName: 'Admin', lastName: 'User', email: 'admin@careflow.edu', role: 'Admin', password: 'password', institution: 'CareFlow', dateAdded: new Date().toISOString() },
      { id: '2', firstName: 'Sarah', lastName: 'Ahmed', email: 'sarah@university.edu', role: 'Student', password: 'password', institution: 'Cairo University', dateAdded: new Date().toISOString() },
      { id: '3', firstName: 'Emily', lastName: 'Chen', email: 'emily@university.edu', role: 'Instructor', password: 'password', institution: 'Harvard Med', dateAdded: new Date().toISOString() }
    ];
    localStorage.setItem('users', JSON.stringify(defaultUsers));
  }
}

// Auth functions
function getUsers() {
  return JSON.parse(localStorage.getItem('users')) || [];
}

function saveUsers(users) {
  localStorage.setItem('users', JSON.stringify(users));
}

function getCurrentUser() {
  const user = localStorage.getItem('currentUser');
  return user ? JSON.parse(user) : null;
}

function loginUser(email, password) {
  const users = getUsers();
  const user = users.find(u => u.email.toLowerCase() === email.toLowerCase() && u.password === password);
  if (user) {
    localStorage.setItem('currentUser', JSON.stringify(user));
    return user;
  }
  return null;
}

function logoutUser() {
  localStorage.removeItem('currentUser');
  window.location.href = 'login.html';
}

function registerNewUser(userData) {
  const users = getUsers();
  if (users.find(u => u.email.toLowerCase() === userData.email.toLowerCase())) {
    return { success: false, message: 'Email already exists' };
  }
  const newUser = {
    id: Date.now().toString(),
    dateAdded: new Date().toISOString(),
    ...userData
  };
  users.push(newUser);
  saveUsers(users);
  return { success: true, user: newUser };
}

// UI Helpers
function updateGlobalUI() {
  const user = getCurrentUser();
  if (!user) return; // Maybe redirect to login if not on public page?

  // Update profile names in sidebars/topbars
  document.querySelectorAll('.sidebar-user-name, .profile-name').forEach(el => {
    el.textContent = `${user.firstName} ${user.lastName}`;
  });
  
  document.querySelectorAll('.sidebar-user-role, .profile-role').forEach(el => {
    el.textContent = user.role;
  });

  document.querySelectorAll('.sidebar-avatar, .profile-avatar').forEach(el => {
    el.textContent = `${user.firstName[0]}${user.lastName[0]}`.toUpperCase();
  });
}

function enforceAuth() {
  const publicPages = ['login.html', 'login (1).html', 'register.html', 'landing.html', 'landing (1).html'];
  const isPublic = publicPages.some(p => window.location.pathname.endsWith(p) || window.location.pathname === '/');
  
  const user = getCurrentUser();
  if (!user && !isPublic) {
    window.location.href = 'login.html';
  } else if (user && isPublic && !window.location.pathname.endsWith('landing.html')) {
    // Redirect logged in users away from login/register
    const dashboard = user.role === 'Admin' ? 'admin-dashboard.html' : 
                     user.role === 'Instructor' ? 'instructor-dashboard.html' : 'student-dashboard.html';
    window.location.href = dashboard;
  }
}

// Run on load
document.addEventListener('DOMContentLoaded', () => {
  initDb();
  // enforceAuth(); // Commented out for now to prevent redirect loops during testing before renaming files
  updateGlobalUI();
  
  // Attach global logout
  document.querySelectorAll('[data-action="logout"]').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      logoutUser();
    });
  });
});

// UI Utility Functions
function showToast(message, type = 'success') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  
  // Icon based on type
  const iconSvg = type === 'success' 
    ? `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--green-500)" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>`
    : `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--red-500)" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
    
  toast.innerHTML = `${iconSvg} <span>${message}</span>`;
  
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease-in forwards';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function setButtonLoading(buttonElement, isLoading, originalText) {
  if (!buttonElement) return;
  if (isLoading) {
    buttonElement.disabled = true;
    buttonElement.dataset.originalText = originalText || buttonElement.innerHTML;
    buttonElement.innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="animation: spin 1s linear infinite; width: 16px; height: 16px; flex-shrink: 0;">
        <circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle>
        <path d="M12 2a10 10 0 0 1 10 10"></path>
      </svg> 
      Processing...
    `;
  } else {
    buttonElement.disabled = false;
    buttonElement.innerHTML = buttonElement.dataset.originalText || originalText;
  }
}

function toggleSidebar() {
  const sidebar = document.querySelector('.sidebar');
  if (!sidebar) return;
  sidebar.style.transform = sidebar.style.transform === 'translateX(0px)' 
    ? 'translateX(-100%)' 
    : 'translateX(0px)';
}
async function fetchActiveCases() {
    try {
        const response = await fetch('/api/cases/');
        const data = await response.json();
        renderCases(data);
    } catch (error) {
        console.error("Error fetching cases:", error);
    }
}