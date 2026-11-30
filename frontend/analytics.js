// Tableau de bord WebCognitive : aucun module externe, tout est dessiné en HTML/CSS/SVG.

// Données par défaut (issues de corpus_statistics.json et des chunks analysés).
// Si votre API expose /analytics/data avec la même structure, elle remplace ces valeurs.
let DATA = {
  "source": "data\\chunks\\chunks_500_100.jsonl",
  "documents": 31,
  "chunks": 6533,
  "avgLength": 434.54,
  "minLength": 165,
  "maxLength": 499,
  "formats": {
    "pdf": 17,
    "html": 8,
    "docx": 4,
    "txt": 2
  },
  "keywordOccurrences": {
    "énergie": 1472,
    "électricité": 1174,
    "éolien": 352,
    "solaire": 360,
    "nucléaire": 647,
    "hydrogène": 248,
    "carbone": 712,
    "renouvelable": 297,
    "consommation": 1657,
    "production": 2066
  },
  "keywordDocuments": {
    "énergie": 28,
    "électricité": 30,
    "éolien": 23,
    "solaire": 19,
    "nucléaire": 24,
    "carbone": 26,
    "consommation": 30,
    "production": 29,
    "hydrogène": 17,
    "renouvelable": 18
  },
  "histogram": {
    "start": 160,
    "step": 20,
    "counts": [
      2,
      1,
      2,
      3,
      0,
      0,
      9,
      266,
      348,
      324,
      383,
      424,
      490,
      485,
      773,
      1152,
      1871
    ]
  },
  "docs": [
    {
      "title": "Documents administratifs. – Année 2026. – N° 3",
      "file": "04_gouvernement_programmation-pluriannuelle.pdf",
      "format": "pdf",
      "chunks": 2948,
      "chars": 1258150
    },
    {
      "title": "11 association-negawa scenario-negawatt-2022-rappo",
      "file": "11_association-negawa_scenario-negawatt-2022-rappo.pdf",
      "format": "pdf",
      "chunks": 1124,
      "chars": 490668
    },
    {
      "title": "06 rte bilan-electrique-2025-rappor",
      "file": "06_rte_bilan-electrique-2025-rappor.pdf",
      "format": "pdf",
      "chunks": 1028,
      "chars": 467187
    },
    {
      "title": "02 ademe transition-s-2050-synthese",
      "file": "02_ademe_transition-s-2050-synthese.pdf",
      "format": "pdf",
      "chunks": 355,
      "chars": 157034
    },
    {
      "title": "09 rte bilan-du-premier-semestre-20",
      "file": "09_rte_bilan-du-premier-semestre-20.pdf",
      "format": "pdf",
      "chunks": 152,
      "chars": 66773
    },
    {
      "title": "07 rte bilan-electrique-2025-princi",
      "file": "07_rte_bilan-electrique-2025-princi.pdf",
      "format": "pdf",
      "chunks": 126,
      "chars": 55989
    },
    {
      "title": "14 ecole-de-paris-du pour-atteindre-la-neutralite",
      "file": "14_ecole-de-paris-du_pour-atteindre-la-neutralite.pdf",
      "format": "pdf",
      "chunks": 109,
      "chars": 45053
    },
    {
      "title": "13 association-negawa scenario-negawatt-2022-diapo",
      "file": "13_association-negawa_scenario-negawatt-2022-diapo.pdf",
      "format": "pdf",
      "chunks": 73,
      "chars": 33974
    },
    {
      "title": "01 rte actualisation-des-futurs-ene",
      "file": "01_rte_actualisation-des-futurs-ene.pdf",
      "format": "pdf",
      "chunks": 57,
      "chars": 25021
    },
    {
      "title": "15 le-journal-des-ent les-ambitions-du-solaire-le",
      "file": "15_le-journal-des-ent_les-ambitions-du-solaire-le.pdf",
      "format": "pdf",
      "chunks": 57,
      "chars": 24179
    },
    {
      "title": "03 ministere-de-la-tr synthese-de-la-reunion-hauts",
      "file": "03_ministere-de-la-tr_synthese-de-la-reunion-hauts.pdf",
      "format": "pdf",
      "chunks": 55,
      "chars": 23395
    },
    {
      "title": "Perspectives pour le système électrique pour l'hiver 2025-2026",
      "file": "08_rte_perspectives-pour-le-systeme.pdf",
      "format": "pdf",
      "chunks": 52,
      "chars": 24415
    },
    {
      "title": "La feuille de route énergétique nationale 2026-2035 enfin dévoilée : publication de la troisième Programmation Pluriannuelle de l’Energie - SEBAN AVOCATS",
      "file": "22_seban-associes_la-feuille-de-route-energeti.html",
      "format": "html",
      "chunks": 43,
      "chars": 18044
    },
    {
      "title": "PPE3 : feuille de route énergétique 2025-2035 pour les pros",
      "file": "24_ekwateur_ppe-3-la-nouvelle-feuille-de.html",
      "format": "html",
      "chunks": 39,
      "chars": 16024
    },
    {
      "title": "Neutralité carbone : les quatre scénarios de \"transition(s)\" de l'Ademe pour 2050",
      "file": "18_localtis-banque-de_neutralite-carbone-les-quatr.html",
      "format": "html",
      "chunks": 35,
      "chars": 15071
    },
    {
      "title": "12 association-negawa un-nouveau-scenario-au-cur-d",
      "file": "12_association-negawa_un-nouveau-scenario-au-cur-d.pdf",
      "format": "pdf",
      "chunks": 33,
      "chars": 13674
    },
    {
      "title": "17 marianne-hauton energie-une-feuille-de-route",
      "file": "17_marianne-hauton_energie-une-feuille-de-route.pdf",
      "format": "pdf",
      "chunks": 33,
      "chars": 14050
    },
    {
      "title": "Un avenir sans nucléaire est possible, selon Négawatt",
      "file": "28_reporterre_un-avenir-sans-nucleaire-est.docx",
      "format": "docx",
      "chunks": 33,
      "chars": 13822
    },
    {
      "title": "Les « Futurs énergétiques 2050 » de RTE en infographies",
      "file": "20_connaissance-des-e_les-futurs-energetiques-2050.html",
      "format": "html",
      "chunks": 29,
      "chars": 12295
    },
    {
      "title": "16 la-tribune la-tribune-pages-16-17-consa",
      "file": "16_la-tribune_la-tribune-pages-16-17-consa.pdf",
      "format": "pdf",
      "chunks": 28,
      "chars": 12540
    },
    {
      "title": "Énergies : la programmation arrive enfin… par décret",
      "file": "23_techniques-de-l-in_energies-la-programmation-ar.html",
      "format": "html",
      "chunks": 25,
      "chars": 10393
    },
    {
      "title": "Futur énergétique de la France : nucléaire et renouvelables, le \"en même temps\" de RTE",
      "file": "19_localtis-banque-de_futur-energetique-de-la-fran.html",
      "format": "html",
      "chunks": 24,
      "chars": 9723
    },
    {
      "title": "Publication de la PPE3",
      "file": "21_blog-landot_publication-de-la-ppe3.html",
      "format": "html",
      "chunks": 13,
      "chars": 5678
    },
    {
      "title": "Crise de la filière des énergies renouvelables provoquée par les atermoiements de l'État",
      "file": "30_senat_question-ecrite-n-07621-h-ma.txt",
      "format": "txt",
      "chunks": 13,
      "chars": 5100
    },
    {
      "title": "La France bat un record historique, mais un obstacle persiste",
      "file": "27_hellowatt_la-france-bat-un-record-hist.docx",
      "format": "docx",
      "chunks": 12,
      "chars": 4815
    },
    {
      "title": "Élection présidentielle : l’association négaWatt présente ses propositions",
      "file": "29_connaissance-des-e_election-presidentielle-l-as.docx",
      "format": "docx",
      "chunks": 9,
      "chars": 3656
    },
    {
      "title": "25 association-negawa presentation-du-scenario-neg",
      "file": "25_association-negawa_presentation-du-scenario-neg.docx",
      "format": "docx",
      "chunks": 8,
      "chars": 3215
    },
    {
      "title": "Bilan électrique 2025 – Auvergne-Rhône-Alpes",
      "file": "10_rte_fiche-presse-bilan-electriqu.pdf",
      "format": "pdf",
      "chunks": 7,
      "chars": 3183
    },
    {
      "title": "Crise de la filière des énergies renouvelables provoquée par les atermoiements de l'État",
      "file": "31_senat_question-ecrite-n-08724-h-ma.txt",
      "format": "txt",
      "chunks": 7,
      "chars": 3020
    },
    {
      "title": "Bilan électrique 2025, premières tendances",
      "file": "05_rte_bilan-electrique-2025-premie.pdf",
      "format": "pdf",
      "chunks": 5,
      "chars": 2388
    },
    {
      "title": "Activité anormale détectée",
      "file": "21_maire-info_transition-s-2050-ce-que-l-a.html",
      "format": "html",
      "chunks": 1,
      "chars": 332
    }
  ]
};

const FORMAT_COLORS = {
    pdf: "#356bdf",
    html: "#7c65dc",
    docx: "#169b76",
    txt: "#d49a32"
};

const nf = new Intl.NumberFormat("fr-FR");
const nf1 = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 1 });

function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

const $ = (id) => document.getElementById(id);

/* ---------- Chiffres clés ---------- */

function renderKpis() {
    const formatCount = Object.keys(DATA.formats).length;
    const perDoc = Math.round(DATA.chunks / DATA.documents);

    const items = [
        ["Documents indexés", nf.format(DATA.documents), `${formatCount} formats différents`],
        ["Segments analysés", nf.format(DATA.chunks), `environ ${nf.format(perDoc)} par document`],
        ["Longueur moyenne", `${nf1.format(DATA.avgLength)} car.`, `de ${DATA.minLength} à ${DATA.maxLength} caractères`],
        ["Thème le plus présent", topKeyword(DATA.keywordOccurrences), `${nf.format(maxValue(DATA.keywordOccurrences))} occurrences`]
    ];

    const root = $("kpis");
    items.forEach(([label, value, note]) => {
        const card = el("div", "kpi");
        card.append(el("div", "kpi-label", label), el("div", "kpi-value", value), el("div", "kpi-note", note));
        root.appendChild(card);
    });
}

function maxValue(obj) {
    return Math.max(...Object.values(obj));
}

function topKeyword(obj) {
    const [word] = Object.entries(obj).sort((a, b) => b[1] - a[1])[0];
    return word.charAt(0).toUpperCase() + word.slice(1);
}

/* ---------- Points d'attention (calculés à partir des données) ---------- */

function renderInsights() {
    const root = $("insights");
    const docs = [...DATA.docs].sort((a, b) => b.chunks - a.chunks);
    const top = docs[0];
    const topShare = Math.round((top.chunks / DATA.chunks) * 100);
    const small = docs.filter((d) => d.chunks <= 2);
    const light = docs.filter((d) => d.chunks < 10).length;

    root.appendChild(el("h2", "", "À savoir sur ce corpus"));

    addInsight(
        root,
        "i",
        `Un seul document pèse ${topShare} % des segments (${nf.format(top.chunks)} sur ${nf.format(DATA.chunks)}) : « ${top.title} ». ` +
        "Il peut dominer les résultats de recherche.",
        false
    );

    addInsight(
        root,
        "i",
        `${light} documents sur ${DATA.documents} ont moins de 10 segments : ils ont peu de chances d’apparaître dans les sources.`,
        false
    );

    if (DATA.vectorStore) {
        const vs = DATA.vectorStore;
        const dim = vs.dimension ? `, de dimension ${vs.dimension}` : "";
        if (vs.matchesChunks) {
            addInsight(root, "i",
                `La base vectorielle contient ${nf.format(vs.vectors)} vecteurs${dim}, soit exactement le nombre de segments : l’indexation est cohérente.`,
                false);
        } else {
            addInsight(root, "!",
                `La base vectorielle contient ${nf.format(vs.vectors)} vecteurs pour ${nf.format(DATA.chunks)} segments : ` +
                "l’indexation est incomplète ou obsolète. Relancez l’indexation.",
                true);
        }
    }

    small.forEach((doc) => {
        addInsight(
            root,
            "!",
            `« ${doc.title} » (${doc.file}) ne contient que ${doc.chunks} segment${doc.chunks > 1 ? "s" : ""} : ` +
            "il s’agit probablement d’une page d’erreur récupérée à la place du contenu. À vérifier ou à retirer du corpus.",
            true
        );
    });

    const sameTitle = findDuplicateTitles();
    if (sameTitle.length) {
        addInsight(
            root,
            "!",
            `Titre identique pour plusieurs fichiers : « ${sameTitle[0]} ». Vérifiez qu’il ne s’agit pas d’un doublon.`,
            true
        );
    }
}

function findDuplicateTitles() {
    const seen = {};
    DATA.docs.forEach((d) => { seen[d.title] = (seen[d.title] || 0) + 1; });
    return Object.keys(seen).filter((title) => seen[title] > 1);
}

function addInsight(root, icon, text, warn) {
    const row = el("div", warn ? "insight warn" : "insight");
    row.append(el("span", "insight-icon", icon), el("span", "", text));
    root.appendChild(row);
}

/* ---------- Donut des formats ---------- */

function renderFormats() {
    const root = $("formats");
    const entries = Object.entries(DATA.formats);
    const total = entries.reduce((sum, [, n]) => sum + n, 0);

    const radius = 62;
    const circumference = 2 * Math.PI * radius;
    const svgNS = "http://www.w3.org/2000/svg";

    const svg = document.createElementNS(svgNS, "svg");
    svg.setAttribute("viewBox", "0 0 170 170");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Répartition des formats de documents");

    const base = document.createElementNS(svgNS, "circle");
    base.setAttribute("cx", 85);
    base.setAttribute("cy", 85);
    base.setAttribute("r", radius);
    base.setAttribute("fill", "none");
    base.setAttribute("stroke", "#eef2f9");
    base.setAttribute("stroke-width", 22);
    svg.appendChild(base);

    let offset = 0;
    entries.forEach(([format, count]) => {
        const length = (count / total) * circumference;
        const arc = document.createElementNS(svgNS, "circle");
        arc.setAttribute("cx", 85);
        arc.setAttribute("cy", 85);
        arc.setAttribute("r", radius);
        arc.setAttribute("fill", "none");
        arc.setAttribute("stroke", FORMAT_COLORS[format] || "#98a3b5");
        arc.setAttribute("stroke-width", 22);
        arc.setAttribute("stroke-dasharray", `${Math.max(length - 2, 0)} ${circumference}`);
        arc.setAttribute("stroke-dashoffset", -offset);
        const title = document.createElementNS(svgNS, "title");
        title.textContent = `${format.toUpperCase()} : ${count} documents`;
        arc.appendChild(title);
        svg.appendChild(arc);
        offset += length;
    });

    const donut = el("div", "donut");
    const center = el("div", "donut-center");
    center.append(el("strong", "", nf.format(total)), el("span", "", "documents"));
    donut.append(svg, center);

    const legend = el("ul", "legend");
    entries.forEach(([format, count]) => {
        const item = el("li");
        const dot = el("span", "dot");
        dot.style.background = FORMAT_COLORS[format] || "#98a3b5";
        item.append(
            dot,
            el("span", "", format.toUpperCase()),
            el("span", "count", `${count} · ${Math.round((count / total) * 100)} %`)
        );
        legend.appendChild(item);
    });

    root.append(donut, legend);
}

/* ---------- Thèmes ---------- */

function renderKeywords(mode) {
    const source = mode === "documents" ? DATA.keywordDocuments : DATA.keywordOccurrences;
    const rows = Object.entries(source).sort((a, b) => b[1] - a[1]);
    const max = rows[0][1];
    const root = $("keywords");
    root.replaceChildren();

    rows.forEach(([word, value]) => {
        const row = el("div", "bar-row");
        const track = el("div", "bar-track");
        const fill = el("div", "bar-fill");
        fill.style.width = `${(value / max) * 100}%`;
        track.appendChild(fill);
        row.append(
            el("span", "bar-label", word.charAt(0).toUpperCase() + word.slice(1)),
            track,
            el("span", "bar-value", nf.format(value))
        );
        row.title = mode === "documents"
            ? `${word} : présent dans ${value} documents sur ${DATA.documents}`
            : `${word} : ${nf.format(value)} occurrences`;
        root.appendChild(row);
    });
}

function setupKeywordTabs() {
    const tabs = document.querySelectorAll("#keyword-tabs .tab");
    tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
            tabs.forEach((t) => t.classList.toggle("active", t === tab));
            renderKeywords(tab.dataset.mode);
        });
    });
}

/* ---------- Histogramme ---------- */

function renderHistogram() {
    const { start, step, counts } = DATA.histogram;
    const max = Math.max(...counts);
    const peak = counts.indexOf(max);
    const root = $("histogram");
    root.replaceChildren();

    const wrap = el("div", "hist-wrap");
    const bars = el("div", "histogram");
    const axis = el("div", "hist-axis");

    counts.forEach((count, index) => {
        const from = start + index * step;
        const to = from + step - 1;
        const col = el("div", index === peak ? "hist-col peak" : "hist-col");
        col.title = `${from} à ${to} caractères : ${nf.format(count)} segments`;

        const bar = el("div", "hist-bar");
        bar.style.height = `${(count / max) * 88}%`;

        const value = el("div", "hist-value", count ? nf.format(count) : "");
        value.style.bottom = `calc(${(count / max) * 88}% + 4px)`;

        col.append(value, bar);
        bars.appendChild(col);
        axis.appendChild(el("span", "", String(from)));
    });

    wrap.append(bars, axis);
    root.appendChild(wrap);
}

/* ---------- Thèmes par document (carte de chaleur) ---------- */

function renderThemes() {
    const withKeywords = DATA.docs.filter((d) => d.keywords);
    if (withKeywords.length === 0) return;

    $("themes-panel").hidden = false;

    const keywords = Object.entries(DATA.keywordOccurrences)
        .sort((a, b) => b[1] - a[1])
        .map(([word]) => word);
    const rows = [...withKeywords].sort((a, b) => b.chunks - a.chunks).slice(0, 12);

    const table = $("heatmap");
    table.replaceChildren();

    const head = el("tr");
    head.appendChild(el("th", "heat-doc-head", "Document"));
    keywords.forEach((word) => {
        const th = el("th", "heat-kw", word.charAt(0).toUpperCase() + word.slice(1));
        head.appendChild(th);
    });
    const thead = el("thead");
    thead.appendChild(head);
    table.appendChild(thead);

    const tbody = el("tbody");
    rows.forEach((doc) => {
        const densities = keywords.map((word) =>
            doc.chars ? ((doc.keywords[word] || 0) / doc.chars) * 1000 : 0
        );
        const rowMax = Math.max(...densities, 0.0001);

        const tr = el("tr");
        const name = el("th", "heat-doc");
        name.append(el("span", "heat-doc-name", doc.title), el("span", "doc-file", doc.file));
        tr.appendChild(name);

        densities.forEach((value, index) => {
            const word = keywords[index];
            const alpha = 0.06 + 0.86 * (value / rowMax);
            const td = el("td", "heat-cell", nf1.format(value));
            td.style.background = `rgba(53, 107, 223, ${alpha.toFixed(2)})`;
            td.style.color = alpha > 0.55 ? "#fff" : "#35507f";
            td.title = `${doc.title} · ${word} : ${nf.format(doc.keywords[word] || 0)} occurrences`;
            tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });
    table.appendChild(tbody);
}

/* ---------- Tableau des documents ---------- */

const tableState = { sortKey: "chunks", sortDir: -1, format: "all", query: "" };

function normalize(text) {
    return String(text).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

function renderTable() {
    const body = $("docs-body");
    body.replaceChildren();

    const query = normalize(tableState.query);
    const rows = DATA.docs
        .filter((d) => tableState.format === "all" || d.format === tableState.format)
        .filter((d) => !query || normalize(d.title + " " + d.file).includes(query))
        .sort((a, b) => {
            const x = a[tableState.sortKey];
            const y = b[tableState.sortKey];
            const result = typeof x === "number" ? x - y : String(x).localeCompare(String(y), "fr");
            return result * tableState.sortDir;
        });

    $("table-count").textContent =
        rows.length === DATA.docs.length
            ? `${DATA.docs.length} documents`
            : `${rows.length} document${rows.length > 1 ? "s" : ""} sur ${DATA.docs.length}`;

    if (rows.length === 0) {
        const tr = el("tr", "empty-row");
        const td = el("td", "", "Aucun document ne correspond à votre recherche.");
        td.colSpan = 4;
        tr.appendChild(td);
        body.appendChild(tr);
        return;
    }

    const maxChunks = Math.max(...DATA.docs.map((d) => d.chunks));

    rows.forEach((doc) => {
        const tr = el("tr");

        const tdName = el("td");
        const title = el("div", "doc-title", doc.title);
        const file = el("span", "doc-file", doc.file);
        tdName.append(title, file);

        const tdFormat = el("td");
        tdFormat.appendChild(el("span", `format-badge ${doc.format}`, doc.format));

        const tdChunks = el("td");
        const share = el("div", "share");
        const track = el("div", "share-track");
        const fill = el("div", "share-fill");
        fill.style.width = `${Math.max((doc.chunks / maxChunks) * 100, 1.5)}%`;
        track.appendChild(fill);
        share.append(track, el("span", "share-num", nf.format(doc.chunks)));
        share.title = `${nf1.format((doc.chunks / DATA.chunks) * 100)} % de tous les segments`;
        tdChunks.appendChild(share);

        const tdChars = el("td", "num", nf.format(doc.chars));

        tr.append(tdName, tdFormat, tdChunks, tdChars);
        body.appendChild(tr);
    });
}

function setupTable() {
    $("doc-search").addEventListener("input", (event) => {
        tableState.query = event.target.value;
        renderTable();
    });

    const chips = $("format-filter");
    const formats = ["all", ...Object.keys(DATA.formats)];
    formats.forEach((format) => {
        const label = format === "all" ? "Tous" : `${format.toUpperCase()} (${DATA.formats[format]})`;
        const chip = el("button", format === "all" ? "chip active" : "chip", label);
        chip.type = "button";
        chip.dataset.format = format;
        chip.addEventListener("click", () => {
            tableState.format = format;
            chips.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
            renderTable();
        });
        chips.appendChild(chip);
    });

    const labels = { title: "Document", format: "Format", chunks: "Segments", chars: "Caractères" };
    const sorters = document.querySelectorAll(".sort");
    sorters.forEach((button) => {
        button.addEventListener("click", () => {
            const key = button.dataset.key;
            if (tableState.sortKey === key) {
                tableState.sortDir *= -1;
            } else {
                tableState.sortKey = key;
                tableState.sortDir = key === "title" || key === "format" ? 1 : -1;
            }
            sorters.forEach((b) => {
                const active = b.dataset.key === tableState.sortKey;
                b.classList.toggle("active", active);
                b.textContent = labels[b.dataset.key] + (active ? (tableState.sortDir === 1 ? " ↑" : " ↓") : "");
            });
            renderTable();
        });
    });
}

/* ---------- Pied de page ---------- */

function renderFooter() {
    const footer = $("dash-footer");
    footer.append(
        el("div", "", `Source : ${DATA.source}`),
        el("div", "", "Indicateurs calculés à partir des segments présents dans le corpus.")
    );
}

/* ---------- Démarrage ---------- */

async function loadData() {
    try {
        const response = await fetch("/analytics/data");
        if (!response.ok) return;
        const remote = await response.json();
        if (remote && remote.docs && remote.formats) DATA = remote;
    } catch {
        // Pas d'endpoint : on garde les données intégrées.
    }
}

async function init() {
    await loadData();
    renderKpis();
    renderInsights();
    renderFormats();
    renderKeywords("occurrences");
    setupKeywordTabs();
    renderHistogram();
    renderThemes();
    setupTable();
    renderTable();
    renderFooter();
}

init();
