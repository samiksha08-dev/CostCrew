const dialog = document.querySelector('#create-dialog');
const createForm = document.querySelector('#create-form');
const titleInput = document.querySelector('#hangout-title');
const dateInput = document.querySelector('#hangout-date');
const coverInput = document.querySelector('#hangout-cover');
const preview = document.querySelector('#cover-preview');
const previewImage = document.querySelector('#cover-preview-img');
const uploadLabel = document.querySelector('#upload-label');
const activeGrid = document.querySelector('#active-grid');
const activeCount = document.querySelector('#active-count');
const historySection = document.querySelector('#history-section');
const memoryStrip = document.querySelector('#memory-strip');
const toast = document.querySelector('#toast');
let selectedCover = '';
let toastTimer;
let profile = { name: 'Sam', email: '' };

try {
  profile = { ...profile, ...JSON.parse(localStorage.getItem('costcrew-profile') || '{}') };
  if (localStorage.getItem('costcrew-theme') === 'dark') document.body.classList.add('dark');
} catch (_) {}

function updateProfileDisplay() {
  const name = profile.name || 'Sam';
  document.querySelector('#profile-name').value = name;
  document.querySelector('#profile-email').value = profile.email || '';
  document.querySelector('#profile-display-name').textContent = name;
  document.querySelector('#profile-display-email').textContent = profile.email || 'Your personal space';
  document.querySelector('#profile-large-avatar').textContent = name.trim().charAt(0).toUpperCase();
  document.querySelectorAll('.avatar-you').forEach(avatar => { if (avatar.id !== 'profile-large-avatar') avatar.textContent = name.trim().charAt(0).toUpperCase(); });
  document.querySelector('#profile-hangout-count').textContent = activeGrid.children.length;
}

function setTheme(isDark) {
  document.body.classList.toggle('dark', isDark);
  const themeButton = document.querySelector('#theme-toggle');
  themeButton.textContent = isDark ? '\u263e' : '\u263c';
  themeButton.setAttribute('aria-label', isDark ? 'Switch to light theme' : 'Switch to dark theme');
  document.querySelector('meta[name="theme-color"]').content = isDark ? '#142724' : '#effaf7';
  document.querySelectorAll('[data-theme-choice]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.themeChoice === (isDark ? 'dark' : 'light'))));
  try { localStorage.setItem('costcrew-theme', isDark ? 'dark' : 'light'); } catch (_) {}
}
setTheme(document.body.classList.contains('dark'));

function openProfile() {
  document.querySelector('#hangout-dashboard').classList.add('hidden');
  document.querySelector('#history-section').classList.add('hidden');
  document.querySelector('#memory-strip').classList.add('hidden');
  document.querySelector('.welcome-row').classList.add('hidden');
  document.querySelector('#open-create').classList.add('hidden');
  document.querySelector('.hangouts-section').classList.add('hidden');
  document.querySelector('.page-footer').classList.add('hidden');
  updateProfileDisplay();
  document.querySelector('#profile-page').classList.remove('hidden');
  updateActiveNav('profile');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function showHub() {
  document.querySelector('#profile-page').classList.add('hidden');
  document.querySelector('#hangout-dashboard').classList.add('hidden');
  document.querySelector('#history-section').classList.add('hidden');
  document.querySelector('#memory-strip').classList.remove('hidden');
  document.querySelector('.welcome-row').classList.remove('hidden');
  document.querySelector('#open-create').classList.remove('hidden');
  document.querySelector('.hangouts-section').classList.remove('hidden');
  document.querySelector('.page-footer').classList.remove('hidden');
  updateActiveNav('home');
  document.querySelector('#home').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

const sampleHangouts = {
  'Cafe Hop & Brunch': { subtitle: 'A little catch-up, a lot of coffee ☕', date: 'Today', members: [{name:'Sam', paid:850, color:'you'},{name:'Ava', paid:1240, color:'a'},{name:'Priya', paid:0, color:'b'},{name:'Kai', paid:560, color:'c'}], expenses:[{title:'Brunch at Little Fern', by:'Ava', amount:1240, icon:'🥐', time:'10:42 AM'},{title:'Coffee stop', by:'Sam', amount:850, icon:'☕', time:'9:18 AM'},{title:'Cab to the cafe', by:'Kai', amount:560, icon:'🚕', time:'Today'}] },
  'Weekend Surf': { subtitle: 'Chasing waves, making stories 🌊', date: 'Sat, Nov 16', members: [{name:'Maya',paid:2400,color:'e'},{name:'Noah',paid:1800,color:'f'},{name:'Sam',paid:1200,color:'you'},{name:'Nina',paid:0,color:'g'},{name:'Leo',paid:0,color:'b'},{name:'Ira',paid:0,color:'c'}], expenses:[{title:'Beach house deposit',by:'Maya',amount:2400,icon:'🏡',time:'Yesterday'},{title:'Groceries & snacks',by:'Noah',amount:1800,icon:'🥑',time:'Yesterday'},{title:'Fuel for the drive',by:'Sam',amount:1200,icon:'⛽',time:'Mon'}] },
  'Goa Road Trip': { subtitle: 'Taking the long way round 🚗', date: 'Dec 21', members: [{name:'Dev',paid:3200,color:'i'},{name:'Asha',paid:1500,color:'j'},{name:'Sam',paid:2100,color:'you'},{name:'Tara',paid:0,color:'k'},{name:'Rohan',paid:0,color:'d'}], expenses:[{title:'Villa booking',by:'Dev',amount:3200,icon:'🏠',time:'Yesterday'},{title:'Road trip playlist fuel',by:'Sam',amount:2100,icon:'⛽',time:'Mon'},{title:'Snacks for the road',by:'Asha',amount:1500,icon:'🍿',time:'Sun'}] }
};
let currentHangout = null;

function formatRupees(amount) {
  return `₹${Number(amount || 0).toLocaleString('en-IN')}`;
}

function openHangout(card) {
  currentHangout = card;
  const title = card.dataset.title || 'Your hangout';
  const data = sampleHangouts[title] || { subtitle: 'New plans, good times ✨', date: card.querySelector('.card-date')?.textContent || 'Just planned', members: [{name:'Sam',paid:0,color:'you'}], expenses:[] };
  document.querySelector('#detail-title').textContent = title;
  document.querySelector('#detail-subtitle').textContent = data.subtitle;
  document.querySelector('#detail-date').textContent = data.date;
  document.querySelector('#detail-date-pill').textContent = `☀ ${data.date}`;
  document.querySelector('#detail-member-count').textContent = `${data.members.length} friends`;
  document.querySelector('#detail-member-short').textContent = data.members.length;
  const total = data.expenses.reduce((sum, item) => sum + item.amount, 0);
  const share = data.members.length ? Math.ceil(total / data.members.length) : 0;
  const myPaid = data.members.find(member => member.name === 'Sam')?.paid || 0;
  document.querySelector('#detail-total').textContent = formatRupees(total);
  document.querySelector('#detail-share').textContent = formatRupees(share);
  document.querySelector('#detail-paid').textContent = formatRupees(myPaid);
  document.querySelector('#detail-expense-count').textContent = data.expenses.length;
  document.querySelector('#detail-balance-note').textContent = myPaid >= share ? 'You’re all caught up!' : `You’re ${formatRupees(share - myPaid)} behind your share`;
  document.querySelector('#contribution-total').textContent = formatRupees(data.members.reduce((sum, member) => sum + member.paid, 0));
  const list = document.querySelector('#contribution-list');
  list.replaceChildren();
  data.members.forEach(member => {
    const row = document.createElement('div'); row.className = 'contribution-row';
    const avatar = document.createElement('span'); avatar.className = `member-avatar mini-${member.color}`; avatar.textContent = member.name[0];
    const name = document.createElement('span'); name.className = 'contribution-name'; name.textContent = member.name === 'Sam' ? 'Sam (you)' : member.name;
    const amount = document.createElement('strong'); amount.textContent = formatRupees(member.paid);
    row.append(avatar, name, amount); list.append(row);
  });
  const activity = document.querySelector('#recent-activity'); activity.replaceChildren();
  data.expenses.slice(0, 3).forEach(item => {
    const row = document.createElement('div'); row.className = 'activity-row';
    const icon = document.createElement('span'); icon.className='activity-icon'; icon.textContent=item.icon;
    const copy = document.createElement('span'); copy.className='activity-copy';
    const label=document.createElement('strong'); label.textContent=item.title;
    const by=document.createElement('small'); by.textContent=`${item.by} · ${item.time}`;
    const amount=document.createElement('b'); amount.className='activity-amount'; amount.textContent=formatRupees(item.amount);
    copy.append(label,by); row.append(icon,copy,amount); activity.append(row);
  });
  if (!data.expenses.length) { const empty=document.createElement('p'); empty.className='empty-activity'; empty.textContent='No expenses yet. Add the first one when you’re ready!'; activity.append(empty); }
  document.querySelector('#hangout-hero').style.setProperty('--hero-image', getComputedStyle(card.querySelector('.card-image')).backgroundImage);
  document.querySelector('#history-section').classList.add('hidden');
  document.querySelector('#memory-strip').classList.add('hidden');
  document.querySelector('#hangout-dashboard').classList.remove('hidden');
  document.querySelector('.welcome-row').classList.add('hidden');
  document.querySelector('#open-create').classList.add('hidden');
  document.querySelector('.hangouts-section').classList.add('hidden');
  document.querySelector('.page-footer').classList.add('hidden');
  updateActiveNav('home');
  document.querySelector('#home').scrollIntoView({behavior:'smooth',block:'start'});
}

document.querySelector('#active-grid').addEventListener('click', event => {
  const imageButton = event.target.closest('.card-image');
  if (imageButton) openHangout(imageButton.closest('.hangout-card'));
});
document.querySelector('#back-to-hub').addEventListener('click', () => {
  document.querySelector('#hangout-dashboard').classList.add('hidden');
  document.querySelector('.welcome-row').classList.remove('hidden');
  document.querySelector('#open-create').classList.remove('hidden');
  document.querySelector('.hangouts-section').classList.remove('hidden');
  document.querySelector('.page-footer').classList.remove('hidden');
  document.querySelector('#memory-strip').classList.remove('hidden');
});
document.querySelector('#hangout-dashboard').addEventListener('click', event => {
  const action = event.target.closest('[data-action]')?.dataset.action;
  if (action === 'add-expense') showToast('Expense entry is coming in the next milestone!');
  if (action === 'settle') showToast('Settlement suggestions are coming soon!');
  if (action === 'members') showToast('Crew details are coming in the Members screen!');
  if (action === 'activity') showToast('Full expense activity is coming in the next milestone!');
});

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove('show'), 2600);
}

function openCreateDialog() {
  createForm.reset();
  resetCover();
  if (typeof dialog.showModal === 'function') dialog.showModal();
  else showToast('Your browser does not support this form.');
  window.setTimeout(() => titleInput.focus(), 50);
}

function resetCover() {
  if (selectedCover) URL.revokeObjectURL(selectedCover);
  selectedCover = '';
  preview.classList.add('hidden');
  previewImage.removeAttribute('src');
  uploadLabel.textContent = 'Choose a photo';
  coverInput.value = '';
}

document.querySelectorAll('[data-action="new"], #open-create').forEach(button => {
  button.addEventListener('click', openCreateDialog);
});

document.querySelectorAll('[data-action="profile"]').forEach(button => button.addEventListener('click', openProfile));
document.querySelector('#profile-back').addEventListener('click', showHub);
document.querySelector('#profile-form').addEventListener('submit', event => {
  event.preventDefault();
  const name = document.querySelector('#profile-name').value.trim();
  if (!name) return;
  profile = { name, email: document.querySelector('#profile-email').value.trim() };
  try { localStorage.setItem('costcrew-profile', JSON.stringify(profile)); } catch (_) {}
  updateProfileDisplay();
  showToast('Your profile is saved!');
});
document.querySelectorAll('[data-theme-choice]').forEach(button => button.addEventListener('click', () => setTheme(button.dataset.themeChoice === 'dark')));

document.querySelectorAll('[data-view="history"]').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelector('#profile-page').classList.add('hidden');
    document.querySelector('#hangout-dashboard').classList.add('hidden');
    document.querySelector('.welcome-row').classList.remove('hidden');
    document.querySelector('#open-create').classList.remove('hidden');
    document.querySelector('.hangouts-section').classList.remove('hidden');
    document.querySelector('.page-footer').classList.remove('hidden');
    historySection.classList.remove('hidden');
    memoryStrip.classList.add('hidden');
    historySection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    updateActiveNav('history');
  });
});

document.querySelectorAll('[data-view="home"]').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelector('#profile-page').classList.add('hidden');
    document.querySelector('#hangout-dashboard').classList.add('hidden');
    document.querySelector('.welcome-row').classList.remove('hidden');
    document.querySelector('#open-create').classList.remove('hidden');
    document.querySelector('.hangouts-section').classList.remove('hidden');
    document.querySelector('.page-footer').classList.remove('hidden');
    historySection.classList.add('hidden');
    memoryStrip.classList.remove('hidden');
    document.querySelector('#home').scrollIntoView({ behavior: 'smooth', block: 'start' });
    updateActiveNav('home');
  });
});

function updateActiveNav(view) {
  document.querySelectorAll('[data-view]').forEach(button => {
    button.classList.toggle('active', button.dataset.view === view);
  });
  document.querySelectorAll('.mobile-nav-item').forEach(button => {
    if (button.dataset.view) button.classList.toggle('active', button.dataset.view === view);
    else button.classList.remove('active');
  });
  document.querySelectorAll('.mobile-nav-item[data-action="profile"]').forEach(button => button.classList.toggle('active', view === 'profile'));
}

document.querySelector('#theme-toggle').addEventListener('click', event => {
  setTheme(!document.body.classList.contains('dark'));
});

coverInput.addEventListener('change', () => {
  const file = coverInput.files && coverInput.files[0];
  if (!file) return;
  if (!file.type.startsWith('image/')) {
    showToast('Please choose an image file.');
    coverInput.value = '';
    return;
  }
  if (selectedCover) URL.revokeObjectURL(selectedCover);
  selectedCover = URL.createObjectURL(file);
  previewImage.src = selectedCover;
  preview.classList.remove('hidden');
  uploadLabel.textContent = file.name.length > 17 ? `${file.name.slice(0, 14)}…` : file.name;
});

document.querySelector('#remove-cover').addEventListener('click', resetCover);

createForm.addEventListener('submit', event => {
  event.preventDefault();
  const title = titleInput.value.trim();
  if (!title) {
    titleInput.focus();
    return;
  }
  const dateValue = dateInput.value;
  const dateLabel = dateValue
    ? new Date(`${dateValue}T00:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
    : 'Just planned';
  const imageStyle = selectedCover
    ? `background-image: linear-gradient(180deg,rgba(9,34,31,.28),rgba(9,34,31,.05) 36%,rgba(5,25,23,.64)),url("${selectedCover}")`
    : 'background-image: linear-gradient(135deg,#63bfae,#2d8178)';
  const card = document.createElement('article');
  card.className = 'hangout-card';
  card.dataset.title = title;
  card.dataset.status = 'active';
  const imageButton = document.createElement('button');
  imageButton.type = 'button';
  imageButton.className = 'card-image';
  imageButton.setAttribute('aria-label', `Open ${title}`);
  imageButton.style.cssText = imageStyle;
  const top = document.createElement('span');
  top.className = 'card-topline';
  top.innerHTML = '<span class="status-dot"></span> ACTIVE';
  const cardTitle = document.createElement('span');
  cardTitle.className = 'card-title';
  cardTitle.textContent = title;
  const bottom = document.createElement('span');
  bottom.className = 'card-bottom';
  bottom.innerHTML = '<span>✨ Fresh plans</span><span>↗</span>';
  imageButton.append(top, cardTitle, bottom);
  const meta = document.createElement('div');
  meta.className = 'card-meta';
  meta.innerHTML = '<div class="avatar-stack"><span class="mini-avatar mini-a">S</span></div><span class="member-count">Just you</span>';
  const date = document.createElement('span');
  date.className = 'card-date';
  date.textContent = dateLabel;
  meta.append(date);
  card.append(imageButton, meta);
  activeGrid.prepend(card);
  activeCount.textContent = `${activeGrid.children.length} plans`;
  dialog.close();
  resetCover();
  showToast(`${title} is ready for your crew! 🎉`);
  card.scrollIntoView({ behavior: 'smooth', block: 'center' });
});

// Give the date field a useful default without forcing a date on the user.
const today = new Date();
const localDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
dateInput.min = localDate;

if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
}
