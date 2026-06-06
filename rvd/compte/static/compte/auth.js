// ── TAB SWITCHER ──
function switchTab(tab) {
  const tabs = ['connexion', 'inscription'];
  tabs.forEach(t => {
    document.getElementById('form-' + t).style.display = (t === tab) ? 'block' : 'none';
    document.getElementById('tab-' + t).classList.toggle('active', t === tab);
  });
  // Hide alert on switch
  const alert = document.getElementById('alert-box');
  if (alert) { alert.style.display = 'none'; }
}

// ── SHOW ALERT ──
function showAlert(id, message, type) {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = type === 'error' ? 'alert-error' : 'alert-success';
  el.textContent = message;
  el.style.display = 'block';
  setTimeout(() => { el.style.display = 'none'; }, 4000);
}

// ── CLIENT: CONNEXION ──
function handleLogin() {
  const email    = document.getElementById('login-email')?.value.trim();
  const password = document.getElementById('login-password')?.value;

  if (!email || !password) {
    showAlert('alert-box', 'Veuillez remplir tous les champs.', 'error');
    return;
  }
  if (!email.includes('@')) {
    showAlert('alert-box', 'Adresse email invalide.', 'error');
    return;
  }

  // Simulate success (replace with real fetch to backend)
  showAlert('alert-box', 'Connexion réussie ! Redirection...', 'success');
  setTimeout(() => {
    window.location.href = 'dashboard_client.php';
  }, 1800);
}

// ── CLIENT: INSCRIPTION ──
function handleRegister() {
  const nom      = document.getElementById('reg-nom')?.value.trim();
  const prenom   = document.getElementById('reg-prenom')?.value.trim();
  const email    = document.getElementById('reg-email')?.value.trim();
  const tel      = document.getElementById('reg-tel')?.value.trim();
  const password = document.getElementById('reg-password')?.value;
  const confirm  = document.getElementById('reg-confirm')?.value;

  if (!nom || !prenom || !email || !tel || !password || !confirm) {
    showAlert('alert-box', 'Veuillez remplir tous les champs.', 'error');
    return;
  }
  if (!email.includes('@')) {
    showAlert('alert-box', 'Adresse email invalide.', 'error');
    return;
  }
  if (password.length < 6) {
    showAlert('alert-box', 'Le mot de passe doit contenir au moins 6 caractères.', 'error');
    return;
  }
  if (password !== confirm) {
    showAlert('alert-box', 'Les mots de passe ne correspondent pas.', 'error');
    return;
  }

  // Simulate success
  showAlert('alert-box', `Compte créé avec succès ! Bienvenue, ${prenom}.`, 'success');
  setTimeout(() => switchTab('connexion'), 2200);
}

// ── ADMIN: LOGIN ──
// function handleAdminLogin() {
//   const username = document.getElementById('admin-username')?.value.trim();
//   const password = document.getElementById('admin-password')?.value;

//   if (!username || !password) {
//     showAlert('alert-admin', 'Veuillez remplir tous les champs.', 'error');
//     return;
//   }

//   // Simulate check (replace with real backend validation)
//   if (username === 'admin' && password === 'admin123') {
//     showAlert('alert-admin', 'Accès autorisé. Redirection...', 'success');
//     setTimeout(() => {
//       window.location.href = 'dashboard_admin.php';
//     }, 1800);
//   } else {
//     showAlert('alert-admin', 'Identifiants incorrects. Veuillez réessayer.', 'error');
//     document.getElementById('admin-password').value = '';
//   }
// }