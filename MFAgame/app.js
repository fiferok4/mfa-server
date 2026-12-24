const tg = window.Telegram.WebApp;
tg.expand();
tg.setHeaderColor('#05120e');

const API_URL = "https://mfa-server-production-71783eda.up.railway.app";
const initData = tg.initData;

const username = tg.initDataUnsafe?.user?.first_name || 'Игрок';
document.getElementById('username').innerText = username;

// --- БАЗЫ ИГРОКОВ ---
const wheelDefense = [
    { name: "Ratiu", color: "#e11d48", img: "img/ratiu.jpg" },
    { name: "Gaspar", color: "#facc15", img: "img/gaspar.jpg" },
    { name: "Egan-Riley", color: "#3b82f6", img: "img/egan-riley.jpg" },
    { name: "Rutty", color: "#a855f7", img: "img/rutty.jpg" },
    { name: "Hernando", color: "#f97316", img: "img/hernando.jpg" },
    { name: "Mickelson", color: "#10b981", img: "img/mickelson.jpg" }
];

const wheelMidfield = [
    { name: "Bernardeschi", color: "#e11d48", img: "img/bernardeschi.jpg" },
    { name: "Kondogbia", color: "#facc15", img: "img/kondogbia.jpg" },
    { name: "Neuhaus", color: "#3b82f6", img: "img/neuhaus.jpg" },
    { name: "Aimar Oroz", color: "#a855f7", img: "img/oroz.jpg" },
    { name: "Ginter", color: "#f97316", img: "img/ginter.jpg" },
    { name: "Moi Gomez", color: "#10b981", img: "img/gomez.jpg" }
];

const wheelAttack = [
    { name: "Son", color: "#e11d48", img: "img/son.jpg" },
    { name: "Reus", color: "#facc15", img: "img/reus.jpg" },
    { name: "Millot", color: "#3b82f6", img: "img/millot.jpg" },
    { name: "Berardi", color: "#a855f7", img: "img/berardi.jpg" },
    { name: "Undav", color: "#f97316", img: "img/undav.jpg" },
    { name: "Lascary", color: "#10b981", img: "img/lascary.jpg" }
];

let currentPlayers = wheelDefense;
let currentWheelType = "def";
let currentCost = 30000;
let loadedImagesCache = {};
let canSpin = true;

const canvas = document.getElementById('wheelCanvas');
const ctx = canvas.getContext('2d');
const spinBtn = document.getElementById('spin-btn');
const balanceText = document.getElementById('user-balance');

const formatNum = (num) => num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");

// --- НАВИГАЦИЯ ---
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        const screenId = btn.getAttribute('data-screen');
        document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
        document.getElementById(screenId).classList.add('active');

        if (screenId === 'screen-profile') loadProfile();
        if (screenId === 'screen-tables') loadStandings('Genesis Division');
    });
});

// --- БАЛАНС ---
async function fetchBalance() {
    try {
        const response = await fetch(`${API_URL}/api/profile`, {
            headers: { "X-Init-Data": initData }
        });
        if (response.ok) {
            const data = await response.json();
            balanceText.innerText = formatNum(data.balance);
        }
    } catch (e) {
        console.error("Сервер недоступен", e);
    }
}

// --- КОЛЕСО ---
function loadImage(url) {
    if (loadedImagesCache[url]) return Promise.resolve(loadedImagesCache[url]);
    return new Promise((resolve) => {
        const img = new Image();
        img.onload = () => {
            loadedImagesCache[url] = img;
            resolve(img);
        };
        img.onerror = () => resolve(null);
        img.src = url;
    });
}

async function drawWheel() {
    const scale = canvas.width / 300;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    const numPlayers = currentPlayers.length;
    const angleStep = (Math.PI * 2) / numPlayers;
    const centerX = 150;
    const centerY = 150;
    const radius = 140;

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const loadedImages = await Promise.all(currentPlayers.map(p => loadImage(p.img)));

    for (let i = 0; i < numPlayers; i++) {
        const startAngle = i * angleStep - Math.PI / 2;
        const endAngle = startAngle + angleStep;

        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, startAngle, endAngle);
        ctx.fillStyle = currentPlayers[i].color;
        ctx.fill();
        ctx.strokeStyle = '#36F4A4';
        ctx.lineWidth = 2;
        ctx.stroke();

        const imgAngle = startAngle + angleStep / 2;
        const imgX = centerX + Math.cos(imgAngle) * (radius * 0.65);
        const imgY = centerY + Math.sin(imgAngle) * (radius * 0.65);

        const img = loadedImages[i];
        ctx.beginPath();
        ctx.arc(imgX, imgY, 26, 0, Math.PI * 2);
        ctx.fillStyle = '#05120e';
        ctx.fill();
        ctx.strokeStyle = '#36F4A4';
        ctx.lineWidth = 2;
        ctx.stroke();

        if (img) {
            ctx.save();
            ctx.beginPath();
            ctx.arc(imgX, imgY, 24, 0, Math.PI * 2);
            ctx.clip();
            ctx.drawImage(img, imgX - 24, imgY - 24, 48, 48);
            ctx.restore();
        } else {
            ctx.fillStyle = '#36F4A4';
            ctx.font = 'bold 24px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(currentPlayers[i].name.charAt(0), imgX, imgY);
        }

        ctx.save();
        ctx.translate(centerX, centerY);
        ctx.rotate(imgAngle);
        ctx.font = "bold 16px Arial";
        ctx.fillStyle = "#ffffff";
        ctx.shadowColor = "#000000";
        ctx.shadowBlur = 6;

        if (imgAngle > Math.PI / 2 && imgAngle < (Math.PI * 1.5)) {
            ctx.rotate(Math.PI);
            ctx.textAlign = "left";
            ctx.fillText(currentPlayers[i].name, -(radius - 10), 5);
        } else {
            ctx.textAlign = "right";
            ctx.fillText(currentPlayers[i].name, radius - 10, 5);
        }
        ctx.restore();
    }

    ctx.beginPath();
    ctx.arc(centerX, centerY, 40, 0, Math.PI * 2);
    ctx.fillStyle = '#05120e';
    ctx.fill();
    ctx.strokeStyle = '#36F4A4';
    ctx.lineWidth = 3;
    ctx.stroke();
}

document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');

        currentWheelType = e.target.getAttribute('data-type');
        if (currentWheelType === 'def') { currentPlayers = wheelDefense; currentCost = 30000; }
        else if (currentWheelType === 'mid') { currentPlayers = wheelMidfield; currentCost = 40000; }
        else if (currentWheelType === 'att') { currentPlayers = wheelAttack; currentCost = 50000; }

        spinBtn.innerText = `Крутить - ${formatNum(currentCost)} MFACoins`;
        drawWheel();
    });
});

drawWheel();
fetchBalance();

let currentRotation = 0;

spinBtn.addEventListener('click', async () => {
    if (!canSpin) {
        tg.showAlert("Ты уже крутил колесо. Лимит: 1 прокрутка в день.");
        return;
    }

    spinBtn.disabled = true;

    try {
        const response = await fetch(`${API_URL}/api/spin`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-Init-Data": initData
            },
            body: JSON.stringify({ type: currentWheelType })
        });

        const data = await response.json();

        if (!response.ok) {
            tg.showAlert(data.detail || "Ошибка при прокрутке");
            spinBtn.disabled = false;
            return;
        }

        balanceText.innerText = formatNum(data.new_balance);
        canSpin = false;

        const randomDegrees = Math.floor(Math.random() * 360) + (360 * 5);
        currentRotation += randomDegrees;
        canvas.style.transform = `rotate(${currentRotation}deg)`;

        setTimeout(() => {
            spinBtn.disabled = false;
            const normalizedRotation = currentRotation % 360;
            const degreesPerSector = 360 / currentPlayers.length;
            const index = Math.floor((360 -normalizedRotation) / degreesPerSector) % currentPlayers.length;
            const winner = currentPlayers[index];
            tg.showAlert(`Выпал: ${winner.name}!`);
        }, 5000);

    } catch (error) {
        tg.showAlert("Сервер недоступен. Проверьте подключение.");
        spinBtn.disabled = false;
    }
});

// --- ПРОФИЛЬ ---
let currentMatchTab = 'upcoming';
let profileDataCache = null;

document.querySelectorAll('.match-switch-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.match-switch-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentMatchTab = btn.getAttribute('data-match');
        renderMatches();
    });
});

document.querySelectorAll('.profile-switch-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.profile-switch-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        const tab = btn.getAttribute('data-tab');
        document.getElementById('players-container').classList.toggle('active', tab === 'players');
        document.getElementById('stats-container').classList.toggle('active', tab === 'stats');
    });
});

async function loadProfile() {
    try {
        const response = await fetch(`${API_URL}/api/profile`, {
            headers: { "X-Init-Data": initData }
        });
        const data = await response.json();
        profileDataCache = data;

        document.getElementById('prof-club').innerText = data.club_name || "Клуб не указан";
        document.getElementById('prof-balance').innerText = `Баланс: ${formatNum(data.balance)} MFACoins`;

        renderMatches();
        loadStats();
    } catch (e) {
        console.error(e);
        tg.showAlert("Ошибка загрузки профиля");
    }
}

function renderMatches() {
    const list = document.getElementById('prof-matches-list');
    list.innerHTML = '';
    if (!profileDataCache) return;

    if (currentMatchTab === 'upcoming') {
        const upcoming = profileDataCache.upcoming || [];
        if (upcoming.length === 0) {
            list.innerHTML = '<li>Нет предстоящих матчей</li>';
        } else {
            upcoming.forEach(m => {
                list.innerHTML += `<li>${m.opponent} — ${m.date}</li>`;
            });
        }
    } else {
        const matches = profileDataCache.matches || [];
        if (matches.length === 0) {
            list.innerHTML = '<li>Пока нет сыгранных матчей</li>';
        } else {
            matches.forEach(m => {
                list.innerHTML += `<li>Против: <b>${m.opponent}</b> | Счет: <b>${m.score}</b> (${m.date})</li>`;
            });
        }
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/api/stats`, {
            headers: { "X-Init-Data": initData }
        });

        const playersTbody = document.getElementById('players-tbody');
        const statsTbody = document.getElementById('stats-tbody');

        if (response.ok) {
            const data = await response.json();
            const stats = data.stats || [];

            playersTbody.innerHTML = '';
            statsTbody.innerHTML = '';

            if (stats.length === 0) {
                playersTbody.innerHTML = '<tr><td colspan="3">Нет данных</td></tr>';
                statsTbody.innerHTML = '<tr><td colspan="4">Нет данных</td></tr>';
                return;
            }

            stats.forEach(s => {
                playersTbody.innerHTML += `<tr>
                    <td>${s.player}</td>
                    <td>${s.goals}</td>
                    <td>${s.assists}</td>
                </tr>`;
                statsTbody.innerHTML += `<tr>
                    <td>${s.player}</td>
                    <td>${s.goals}</td>
                    <td>${s.assists}</td>
                    <td>${s.matches}</td>
                </tr>`;
            });
        } else {
            playersTbody.innerHTML = '<tr><td colspan="3">Статистика пока недоступна</td></tr>';
            statsTbody.innerHTML = '<tr><td colspan="4">Статистика пока недоступна</td></tr>';
        }
    } catch (e) {
        console.error("Ошибка загрузки статистики", e);
    }
}

// --- ТАБЛИЦЫ (в стиле «Темщик») ---
let standingsData = null;

async function loadStandings(divisionName = "Genesis Division") {
    try {
        if (!standingsData) {
            const response = await fetch(`${API_URL}/api/standings`);
            standingsData = await response.json();
        }

        const container = document.getElementById('standings-container');
        container.innerHTML = '';

        const rows = standingsData.standings.filter(r => r[0] === divisionName);

        if (rows.length === 0) {
            container.innerHTML = '<p>Нет данных для этого дивизиона</p>';
            return;
        }

        let tableClass = 'league-table';
        if (divisionName.includes('Genesis')) tableClass += ' genesis-table';
        if (divisionName.includes('Ascendant')) tableClass += ' ascendant-table';
        if (divisionName.includes('Sovereign')) tableClass += ' sovereign-table';
        if (divisionName.includes('Imperium')) tableClass += ' imperium-table';

        let html = `<table class="${tableClass}"><thead><tr>
            <th>#</th><th>Клуб</th><th>И</th><th>В</th><th>Н</th><th>П</th>
            <th>ЗГ</th><th>ПГ</th><th>Р-Г</th>
        </tr></thead><tbody>`;

        rows.forEach(row => {
            const place = row[2];
            const club = row[3];
            const played = row[5];
            const wins = row[6];
            const draws = row[7];
            const losses = row[8];
            const goalsFor = row[9];
            const goalsAgainst = row[10];
            const goalDiff = row[11];

            const logoName = club.toLowerCase().replace(/\s+/g, '_').replace(/[^a-z0-9_]/g, '');
            const logoUrl = `img/logos/${logoName}.png`;

            const diffClass = goalDiff >= 0 ? 'goal-diff-positive' : 'goal-diff-negative';
            const diffText = goalDiff >= 0 ? `+${goalDiff}` : `${goalDiff}`;

            html += `<tr>
                <td>${place}</td>
                <td class="club-cell">
                    <img src="${logoUrl}" class="club-logo-table" onerror="this.style.display='none'">
                    ${club}
                </td>
                <td>${played}</td>
                <td>${wins}</td>
                <td>${draws}</td>
                <td>${losses}</td>
                <td>${goalsFor}</td>
                <td>${goalsAgainst}</td>
                <td class="${diffClass}">${diffText}</td>
            </tr>`;
        });

        html += `</tbody></table>`;
        container.innerHTML = html;

    } catch (e) {
        console.error("Ошибка загрузки таблиц", e);
    }
}

document.querySelectorAll('.div-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.div-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        loadStandings(tab.getAttribute('data-div'));
    });
});
// === КУБКИ ===
let currentCup = 'Genesis Cup';

document.querySelectorAll('.cup-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.cup-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        currentCup = tab.getAttribute('data-cup');
        loadCup(currentCup);
    });
});

async function loadCup(cupName) {
    try {
        const response = await fetch(`${API_URL}/api/cup/${encodeURIComponent(cupName)}`);
        const data = await response.json();
        const container = document.getElementById('cup-container');

        if (!data.matches || data.matches.length === 0) {
            container.innerHTML = '<p style="text-align:center;color:#a7f3d0;">Нет данных для этого кубка</p>';
            return;
        }

        let html = '';
        const rounds = {};
        data.matches.forEach(m => {
            if (!rounds[m.round]) rounds[m.round] = [];
            rounds[m.round].push(m);
        });

        Object.keys(rounds).sort((a, b) => a - b).forEach(round => {
            html += `<div class="cup-round-title">Раунд ${round}</div>`;
            rounds[round].forEach(m => {
                html += `<div class="cup-match">
                    <span class="team">${m.team1}</span>
                    <span class="score">${m.score1} - ${m.score2}</span>
                    <span class="team" style="text-align:right;">${m.team2}</span>
                </div>`;
            });
        });

        container.innerHTML = html;
    } catch (e) {
        console.error("Ошибка загрузки кубка", e);
    }
}

// Переключение вкладок "Таблица / Бомбардиры / Ассисты"
let currentTableMode = 'table';

document.querySelectorAll('.table-mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.table-mode-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentTableMode = btn.getAttribute('data-mode');

        document.getElementById('standings-container').style.display = currentTableMode === 'table' ? 'block' : 'none';
        document.getElementById('top-players-container').style.display = currentTableMode === 'table' ? 'none' : 'block';

        if (currentTableMode === 'scorers' || currentTableMode === 'assisters') {
            loadTopPlayers(currentTableMode);
        }
    });
});

async function loadTopPlayers(mode) {
    try {
        const response = await fetch(`${API_URL}/api/top_players`);
        const data = await response.json();
        const container = document.getElementById('top-players-container');

        const list = mode === 'scorers' ? data.scorers : data.assisters;
        const title = mode === 'scorers' ? 'Лучшие бомбардиры' : 'Лучшие ассистенты';

        let html = `<h3 style="text-align:center;margin:10px 0;">${title}</h3>`;
        html += `<table class="league-table"><thead><tr>
            <th>#</th><th>Игрок</th><th>Клуб</th><th>Голы</th><th>Ассисты</th><th>Матчи</th>
        </tr></thead><tbody>`;

        list.forEach((p, i) => {
            html += `<tr>
                <td>${i + 1}</td>
                <td>${p.player}</td>
                <td>${p.club}</td>
                <td>${p.goals}</td>
                <td>${p.assists}</td>
                <td>${p.matches}</td>
            </tr>`;
        });

        html += `</tbody></table>`;
        container.innerHTML = html;
    } catch (e) {
        console.error("Ошибка загрузки бомбардиров", e);
    }
}