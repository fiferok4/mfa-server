const { ChallengeClient } = require("challenge-place-client");
const axios = require("axios");

const LINK_CODE = "6b1bf7e82320f7746cdef80c";
const PYTHON_API = "https://mfa-server-production-71783eda.up.railway.app";

const challenge = new ChallengeClient({
    linkCode: LINK_CODE,
    lang: "ru",
});

// Сопоставление названий кубков с тем, что приходит из плейса
function detectCupName(match) {
    const stageName = (match.stage?.name || match.round?.name || "").toLowerCase();
    const roundName = (match.round?.name || "").toLowerCase();

    // Ищем ключевые слова в названии стадии/раунда
    if (stageName.includes("genesis") || roundName.includes("genesis")) return "Genesis Cup";
    if (stageName.includes("ascendant") || roundName.includes("ascendant")) return "Ascendant Cup";
    if (stageName.includes("sovereign") || roundName.includes("sovereign")) return "Sovereign Cup";
    if (stageName.includes("imperium") || roundName.includes("imperium")) return "Imperium Cup";
    if (stageName.includes("chaos") || roundName.includes("chaos")) return "Chaos Cup";

    return null; // если не кубок — пропускаем
}

async function sync() {
    try {
        console.log("Получаем все матчи из Challenge Place...");
        const matches = await challenge.getMatches();

        const cupMatches = [];

        for (const match of matches) {
            const cupName = detectCupName(match);
            if (!cupName) continue;

            // Извлекаем данные
            const team1 = match.homeCompetitorInfo?.name || match.home?.name || "Unknown";
            const team2 = match.awayCompetitorInfo?.name || match.away?.name || "Unknown";
            const score1 = match.homeScore ?? match.score?.home ?? 0;
            const score2 = match.awayScore ?? match.score?.away ?? 0;
            const round = match.round?.number || match.roundNumber || 0;

            cupMatches.push({
                cup_name: cupName,
                round: round,
                team1: team1,
                score1: score1,
                score2: score2,
                team2: team2,
            });
        }

        console.log(`Найдено кубковых матчей: ${cupMatches.length}`);

        // Отправляем на Python-сервер
        await axios.post(`${PYTHON_API}/api/sync_cups`, { matches: cupMatches });
        console.log("Кубки синхронизированы");

    } catch (e) {
        console.error("Ошибка синхронизации кубков:", e.message);
    }
}

sync();