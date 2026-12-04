// =====================================================================
// WebCognitive Engine : interface de chat
// =====================================================================

const form = document.getElementById("chat-form");
const input = document.getElementById("question-input");
const sendButton = document.getElementById("send-button");
const messages = document.getElementById("chat-messages");
const welcome = document.getElementById("welcome");
const newChatButton = document.getElementById("new-chat");
const corpusInfo = document.getElementById("corpus-info");

const statusDot = document.getElementById("status-dot");
const statusText = document.getElementById("status-text");

const TOP_K = 5;
const SEND_LABEL = 'Envoyer <span aria-hidden="true">↑</span>';

// Titres lisibles des documents : { "nom_de_fichier.pdf": "Titre" }, chargé depuis le tableau de bord.
let documentTitles = {};
let currentRequest = null; // { controller } de la question en cours

function createElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
}

function scrollToBottom(element) {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    element.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "end" });
}

// ---------------------------------------------------------------------
// Texte de la réponse : paragraphes, listes et gras (sans innerHTML)
// ---------------------------------------------------------------------

function appendInline(parent, text) {
    String(text).split(/\*\*(.+?)\*\*/g).forEach((part, index) => {
        if (!part) return;
        if (index % 2 === 1) parent.appendChild(createElement("strong", "", part));
        else parent.appendChild(document.createTextNode(part));
    });
}

function renderAnswerText(container, text) {
    container.replaceChildren();
    const bullet = /^([-*•])\s+/;
    const numbered = /^\d+[.)]\s+/;

    String(text).trim().split(/\n{2,}/).forEach((block) => {
        let paragraph = null;
        let list = null;

        block.split("\n").map((l) => l.trim()).filter(Boolean).forEach((line) => {
            const isBullet = bullet.test(line);
            const isNumbered = !isBullet && numbered.test(line);

            if (isBullet || isNumbered) {
                const tag = isBullet ? "UL" : "OL";
                if (!list || list.tagName !== tag) {
                    list = container.appendChild(createElement(tag.toLowerCase()));
                }
                paragraph = null;
                appendInline(list.appendChild(createElement("li")), line.replace(isBullet ? bullet : numbered, ""));
            } else {
                list = null;
                if (!paragraph) paragraph = container.appendChild(createElement("p"));
                else paragraph.appendChild(document.createElement("br"));
                appendInline(paragraph, line);
            }
        });
    });
}

// ---------------------------------------------------------------------
// Messages
// ---------------------------------------------------------------------

function addUserMessage(text) {
    if (welcome) welcome.hidden = true;

    const message = createElement("article", "message user");
    const body = createElement("div", "message-body");
    body.appendChild(createElement("div", "user-question", text));
    message.append(body, createElement("div", "message-avatar", "V"));
    messages.appendChild(message);
    scrollToBottom(message);
    return message;
}

// Crée la bulle de l'assistant avec son état de chargement.
function addAssistantMessage() {
    const message = createElement("article", "message assistant");
    message.appendChild(createElement("div", "message-avatar", "W"));

    const body = createElement("div", "message-body");
    body.appendChild(createElement("div", "message-label", "WebCognitive Assistant"));

    const card = createElement("div", "answer-card");
    body.appendChild(card);

    message.appendChild(body);
    messages.appendChild(message);
    scrollToBottom(message);

    return { message, body, card };
}

function showLoading(card, onCancel) {
    card.replaceChildren();
    card.className = "answer-card is-loading";

    const row = createElement("div", "loading-row");
    const dots = createElement("span", "typing");
    dots.setAttribute("aria-hidden", "true");
    dots.append(createElement("i"), createElement("i"), createElement("i"));

    const label = createElement("span", "loading-label", "Recherche dans les documents puis rédaction de la réponse…");
    const timer = createElement("span", "loading-timer", "0 s");

    const cancel = createElement("button", "link-button", "Annuler");
    cancel.type = "button";
    cancel.addEventListener("click", onCancel);

    row.append(dots, label, timer, cancel);
    card.appendChild(row);

    const start = Date.now();
    const interval = setInterval(() => {
        timer.textContent = `${Math.round((Date.now() - start) / 1000)} s`;
    }, 1000);

    return () => clearInterval(interval);
}

function showAnswer(card, answer, seconds, noAnswer) {
    card.replaceChildren();
    card.className = "answer-card" + (noAnswer ? " is-unknown" : "");

    card.appendChild(
        createElement("div", "answer-heading", noAnswer ? "ⓘ Information introuvable dans les documents" : "✦ Réponse")
    );

    const text = createElement("div", "answer-text");
    renderAnswerText(text, answer || "Aucune réponse n'a été retournée.");
    card.appendChild(text);

    const footer = createElement("div", "answer-footer");
    footer.appendChild(createElement("span", "answer-time", `Réponse en ${seconds} s`));

    const copy = createElement("button", "copy-button", "Copier la réponse");
    copy.type = "button";
    copy.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(text.innerText);
            copy.textContent = "Copié ✓";
        } catch {
            copy.textContent = "Copie indisponible";
        }
        setTimeout(() => { copy.textContent = "Copier la réponse"; }, 1800);
    });
    footer.appendChild(copy);
    card.appendChild(footer);
}

function showError(card, message, onRetry) {
    card.replaceChildren();
    card.className = "answer-card is-error";

    card.appendChild(createElement("div", "answer-heading", "⚠ La réponse n'a pas pu être obtenue"));
    card.appendChild(createElement("p", "error-text", message));
    card.appendChild(createElement("p", "error-hint", "Vérifiez que l'API et Ollama sont démarrés, puis réessayez."));

    if (onRetry) {
        const retry = createElement("button", "copy-button", "Réessayer");
        retry.type = "button";
        retry.addEventListener("click", onRetry);
        card.appendChild(retry);
    }
}

// ---------------------------------------------------------------------
// Documents et extraits
// ---------------------------------------------------------------------

const FORMATS = {
    pdf: { label: "PDF", icon: "📕" },
    html: { label: "Page web", icon: "🌐" },
    htm: { label: "Page web", icon: "🌐" },
    docx: { label: "Word", icon: "📘" },
    doc: { label: "Word", icon: "📘" },
    txt: { label: "Texte", icon: "📄" },
    md: { label: "Markdown", icon: "📄" }
};

function getSourceFormat(filename) {
    const extension = String(filename || "").split(".").pop().toLowerCase();
    return FORMATS[extension] || { label: "Document", icon: "📄" };
}

// Éditeurs reconnus d'après le début du nom de fichier (les noms de fichiers sont tronqués).
const PUBLISHERS = [
    [/^rte/, "RTE"],
    [/^ademe/, "ADEME"],
    [/negawa/, "négaWatt"],
    [/^senat/, "Sénat"],
    [/^gouvernement/, "Gouvernement"],
    [/^ministere/, "Ministère de la Transition écologique"],
    [/seban/, "Seban & Associés"],
    [/^la-tribune/, "La Tribune"],
    [/^marianne/, "Marianne"],
    [/^reporterre/, "Reporterre"],
    [/^localtis/, "Localtis"],
    [/^connaissance-des-e/, "Connaissance des énergies"],
    [/^ekwateur/, "Ekwateur"],
    [/^hellowatt/, "Hellowatt"],
    [/^blog-landot/, "Landot Avocats"],
    [/^techniques-de-l-in/, "Techniques de l'ingénieur"],
    [/^le-journal-des-ent/, "Le Journal des Entreprises"],
    [/^ecole-de-paris/, "École de Paris du management"]
];

function capitalize(text) {
    return text.charAt(0).toUpperCase() + text.slice(1);
}

// « 22_seban-associes_la-feuille-de-route-energeti.html » -> { title, publisher }
function describeDocument(filename) {
    const base = String(filename || "").split(/[\\/]/).pop();
    const stem = base.replace(/\.[^.]+$/, "");
    const parts = stem.replace(/^\d+_/, "").split("_");

    const publisherSlug = parts.length > 1 ? parts[0] : "";
    const match = PUBLISHERS.find(([pattern]) => pattern.test(publisherSlug));

    const fallbackTitle = capitalize(
        (parts.length > 1 ? parts.slice(1).join(" ") : parts[0]).replace(/-/g, " ").trim()
    );
    const title = (documentTitles[base] || "").trim() || fallbackTitle || base;

    return { title, publisher: match ? match[1] : "" };
}

// Mots vides ignorés lors de la mise en évidence des mots de la question.
const STOP_WORDS = new Set([
    "quel", "quels", "quelle", "quelles", "était", "etait", "sont", "dans",
    "pour", "avec", "cette", "ces", "des", "les", "une", "que", "qui",
    "quoi", "comment", "combien", "est", "été", "aux", "sur", "par",
    "plus", "moins", "entre", "france"
]);

// Caractères parasites des PDF : usage privé, non assignés, contrôles, remplacement, carrés.
const JUNK = "[\\p{Co}\\p{Cn}\\p{Cc}\\uFFFD\\u00AD\\u25A1\\u25AF]";

// Rend un extrait lisible : recolle les mots coupés, retire le bruit des graphiques.
function cleanExcerpt(raw, maxChars = 900) {
    let text = String(raw || "")
        .replace(/\r/g, "")
        .replace(/\s*\n\s*/g, " ")
        // Mot coupé par un caractère parasite : « énergé ▯ tique » -> « énergétique »
        .replace(new RegExp(`(\\p{L}) ?${JUNK}+ ?(\\p{L})`, "gu"), "$1$2")
        .replace(new RegExp(`${JUNK}+`, "gu"), " ")
        .replace(/(?:\b(?:19|20)\d{2}\b\s*){4,}/g, " ")  // axes : 2010 2011 2012...
        .replace(/^\s*(?:GW|TWh|MW|%)\s+/i, "")
        .replace(/\s{2,}/g, " ")
        .replace(/\s+([.,;:!?])/g, "$1")
        .trim();

    if (text.length > maxChars) {
        text = text.slice(0, maxChars).replace(/\s+\S*$/, "") + "…";
    }

    if (/^[a-zéèêàâîôûç(]/.test(text)) text = "… " + text;
    if (!/[.!?…»)]$/.test(text)) text += " …";

    return text;
}

function getKeywords(question) {
    return [...new Set(
        String(question || "")
            .toLowerCase()
            .split(/[^a-zàâäçéèêëîïôöùûüœ0-9-]+/i)
            .filter((word) => word.length >= 4 && !STOP_WORDS.has(word))
    )];
}

// Ajoute le texte dans un élément en surlignant les mots-clés (sans innerHTML).
function appendHighlighted(element, text, keywords) {
    if (keywords.length === 0) {
        element.textContent = text;
        return;
    }

    const escaped = keywords.map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    const pattern = new RegExp(`(${escaped.join("|")})`, "gi");

    text.split(pattern).forEach((part, index) => {
        if (index % 2 === 1) element.appendChild(createElement("mark", "source-mark", part));
        else if (part) element.appendChild(document.createTextNode(part));
    });
}

// Proximité en % à partir de la distance cosinus (si l'API la renvoie).
function getRelevance(source) {
    const distance = Number(source.distance);
    if (!Number.isFinite(distance)) return null;
    return Math.max(0, Math.min(100, Math.round((1 - distance) * 100)));
}

// Regroupe les passages par document (ordre d'apparition) et retire les doublons.
function groupByDocument(sources) {
    const groups = new Map();

    sources.forEach((source) => {
        const file = source.source_file || "Document sans nom";
        const text = cleanExcerpt(source.excerpt);
        if (!groups.has(file)) groups.set(file, { file, passages: [], best: null, seen: new Set() });
        const group = groups.get(file);

        const key = text.slice(0, 120);
        if (group.seen.has(key)) return;
        group.seen.add(key);

        const relevance = getRelevance(source);
        group.passages.push({ text, relevance, page: source.page });
        if (relevance !== null && (group.best === null || relevance > group.best)) group.best = relevance;
    });

    return [...groups.values()];
}

function buildPassage(passage, keywords) {
    const wrapper = createElement("div", "passage");

    const excerpt = createElement("p", "passage-text clamp");
    if (passage.text.trim()) appendHighlighted(excerpt, passage.text, keywords);
    else excerpt.textContent = "Aucun extrait disponible pour cette référence.";
    wrapper.appendChild(excerpt);

    const meta = [];
    if (passage.page) meta.push(`page ${passage.page}`);
    if (passage.relevance !== null) meta.push(`proximité ${passage.relevance} %`);
    if (meta.length) wrapper.appendChild(createElement("span", "passage-meta", meta.join(" · ")));

    if (passage.text.length > 230) {
        const toggle = createElement("button", "link-button", "Voir plus");
        toggle.type = "button";
        toggle.addEventListener("click", () => {
            const collapsed = excerpt.classList.toggle("clamp");
            toggle.textContent = collapsed ? "Voir plus" : "Voir moins";
        });
        wrapper.appendChild(toggle);
    }

    return wrapper;
}

// Sources regroupées par document : une ligne par document, passages dépliables.
function addSources(body, rawSources, question = "", inconclusive = false) {
    if (!Array.isArray(rawSources) || rawSources.length === 0) {
        body.appendChild(createElement("p", "no-sources", "Aucune source documentaire n'a été retournée."));
        return;
    }

    const groups = groupByDocument(rawSources);
    const keywords = getKeywords(question);
    const passageCount = groups.reduce((n, g) => n + g.passages.length, 0);

    const section = createElement("section", "sources");
    section.setAttribute("aria-label", "Sources documentaires");

    const head = createElement("div", "sources-head");
    head.appendChild(
        createElement("strong", "", inconclusive ? "Passages les plus proches de la question" : "Sources utilisées")
    );
    head.appendChild(
        createElement(
            "span",
            "sources-count",
            `${groups.length} document${groups.length > 1 ? "s" : ""} · ${passageCount} passage${passageCount > 1 ? "s" : ""}`
        )
    );
    section.appendChild(head);

    if (inconclusive) {
        section.appendChild(
            createElement("p", "sources-note", "Aucun de ces passages ne contient la réponse : ce sont seulement les plus proches.")
        );
    }

    const list = createElement("div", "src-list");

    groups.forEach((group) => {
        const info = describeDocument(group.file);
        const format = getSourceFormat(group.file);

        const details = document.createElement("details");
        details.className = "src" + (inconclusive ? " dim" : "");

        const summary = document.createElement("summary");
        summary.className = "src-summary";
        summary.appendChild(createElement("span", "src-icon", format.icon));

        const main = createElement("span", "src-main");
        const title = createElement("span", "src-title", info.title);
        title.title = info.title;
        main.appendChild(title);

        const meta = [info.publisher, format.label].filter(Boolean);
        meta.push(`${group.passages.length} passage${group.passages.length > 1 ? "s" : ""}`);
        main.appendChild(createElement("span", "src-meta", meta.join(" · ")));
        summary.appendChild(main);

        if (group.best !== null) {
            const score = createElement("span", "src-score", `${group.best} %`);
            score.title = "Proximité entre la question et le passage le plus proche de ce document. Ce n'est pas une probabilité que la réponse soit exacte.";
            summary.appendChild(score);
        }

        summary.appendChild(createElement("span", "src-chevron"));
        details.appendChild(summary);

        const passages = createElement("div", "src-body");
        group.passages.forEach((p) => passages.appendChild(buildPassage(p, keywords)));
        details.appendChild(passages);

        list.appendChild(details);
    });

    section.appendChild(list);
    body.appendChild(section);
}

// ---------------------------------------------------------------------
// Appels à l'API
// ---------------------------------------------------------------------

async function checkApi() {
    try {
        const response = await fetch("/health");
        if (!response.ok) throw new Error("API indisponible");
        const data = await response.json();

        statusDot.className = "status-dot online";
        statusText.textContent = `API connectée · ${Number(data.segments).toLocaleString("fr-FR")} passages`;
    } catch {
        statusDot.className = "status-dot offline";
        statusText.textContent = "API indisponible";
    }
}

// Titres des documents et taille du corpus (alimentés par le tableau de bord).
async function loadCorpusInfo() {
    try {
        const response = await fetch("/analytics/data");
        if (!response.ok) return;
        const data = await response.json();

        (data.docs || []).forEach((doc) => {
            if (doc.file && doc.title) documentTitles[doc.file] = doc.title;
        });

        if (corpusInfo && data.documents && data.chunks) {
            corpusInfo.textContent =
                `${data.documents} documents · ${Number(data.chunks).toLocaleString("fr-FR")} passages indexés`;
            corpusInfo.hidden = false;
        }
    } catch {
        // Facultatif : sans ces données, les titres sont déduits des noms de fichiers.
    }
}

function setBusy(busy) {
    sendButton.disabled = busy;
    sendButton.innerHTML = busy ? "Recherche…" : SEND_LABEL;
}

async function answerQuestion(question, assistant) {
    const controller = new AbortController();
    currentRequest = { controller };
    setBusy(true);

    const retry = () => {
        if (sendButton.disabled) return;
        answerQuestion(question, assistant);
    };

    assistant.body.querySelectorAll(".sources, .no-sources").forEach((n) => n.remove());
    const stopTimer = showLoading(assistant.card, () => controller.abort());
    const started = Date.now();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question, top_k: TOP_K }),
            signal: controller.signal
        });

        let data = {};
        try { data = await response.json(); } catch { /* réponse non JSON */ }

        if (!response.ok) {
            throw new Error(data.detail || `Erreur HTTP ${response.status}`);
        }

        const seconds = Math.max(1, Math.round((Date.now() - started) / 1000));
        const noAnswer = /^\s*je ne sais pas/i.test(data.answer || "");

        showAnswer(assistant.card, data.answer, seconds, noAnswer);
        const best = Math.max(0, ...(data.sources || []).map((s) => getRelevance(s) ?? 0));
     addSources(assistant.body, data.sources, question, noAnswer || best < 60);
    } catch (error) {
        if (error.name === "AbortError") {
            assistant.card.replaceChildren();
            assistant.card.className = "answer-card";
            assistant.card.appendChild(createElement("p", "answer-time", "Question annulée."));
            const again = createElement("button", "copy-button", "Relancer");
            again.type = "button";
            again.addEventListener("click", retry);
            assistant.card.appendChild(again);
        } else {
            showError(assistant.card, error.message, retry);
        }
    } finally {
        stopTimer();
        currentRequest = null;
        setBusy(false);
        input.focus();
        scrollToBottom(assistant.message);
    }
}

function sendQuestion(question) {
    const cleanQuestion = question.trim();
    if (!cleanQuestion || sendButton.disabled) return;

    addUserMessage(cleanQuestion);
    input.value = "";
    input.style.height = "auto";

    answerQuestion(cleanQuestion, addAssistantMessage());
}

// ---------------------------------------------------------------------
// Événements
// ---------------------------------------------------------------------

form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendQuestion(input.value);
});

input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        form.requestSubmit();
    }
});

input.addEventListener("input", () => {
    input.style.height = "auto";
    input.style.height = `${Math.min(input.scrollHeight, 150)}px`;
});

document.querySelectorAll(".suggestion").forEach((button) => {
    button.addEventListener("click", () => sendQuestion(button.dataset.question || ""));
});

newChatButton.addEventListener("click", () => {
    if (currentRequest) currentRequest.controller.abort();

    messages.querySelectorAll(".message").forEach((message) => message.remove());
    if (welcome) welcome.hidden = false;

    input.value = "";
    input.style.height = "auto";
    input.focus();
});

checkApi();
loadCorpusInfo();
