// ======================================
// BARRE D'ADRESSE / RECHERCHE
// ======================================

function searchFromBar(event) {

    event.preventDefault();

    const input = document.getElementById("addressBar");

    const text = input.value.trim();

    if (text === "") {
        return;
    }

    // Si c'est une adresse web
    if (
        text.startsWith("https://") ||
        text.startsWith("http://")
    ) {
        window.location.href = text;
        return;
    }

    // Si c'est une adresse du type youtube.com
    if (
        text.includes(".") &&
        !text.includes(" ")
    ) {
        window.location.href = "https://" + text;
        return;
    }

    // Sinon → recherche Google
    const googleUrl =
        "https://www.google.com/search?q=" +
        encodeURIComponent(text);

    window.location.href = googleUrl;
}


// ======================================
// RECHERCHE AU MILIEU DE LA PAGE
// ======================================

function search() {

    const input = document.getElementById("homeSearch");

    const text = input.value.trim();

    if (text === "") {
        return;
    }

    const googleUrl =
        "https://www.google.com/search?q=" +
        encodeURIComponent(text);

    window.location.href = googleUrl;
}


// Bouton de recherche
document.getElementById("searchButton").addEventListener(
    "click",
    search
);


// Recherche avec la touche Entrée
document.getElementById("homeSearch").addEventListener(
    "keydown",
    function(event) {

        if (event.key === "Enter") {
            search();
        }

    }
);