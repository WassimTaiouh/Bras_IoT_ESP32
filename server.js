// Serveur Node pour l'interface du bras motorisé.
// - sert la page web (index.html)
// - ouvre un serveur WebSocket qui reçoit les ordres des sliders ("S0:90")
//
// La page et le WebSocket sont sur le MÊME port (8080).
//
// Lancement :
//   1. npm install
//   2. node server.js
//   3. ouvre http://localhost:8080/ dans un navigateur
//
// Pour piloter ton bras : complète la fonction envoyerAuBras() plus bas.

const http = require("http");
const fs = require("fs");
const path = require("path");
const { WebSocketServer } = require("ws");

const PORT = 8080;

// --- Serveur web : envoie index.html ---
const server = http.createServer((req, res) => {
  if (req.url === "/" || req.url === "/index.html") {
    fs.readFile(path.join(__dirname, "index.html"), (err, data) => {
      if (err) {
        res.writeHead(500);
        res.end("Erreur : index.html introuvable");
        return;
      }
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(data);
    });
  } else {
    res.writeHead(404);
    res.end("Not found");
  }
});

// --- Serveur WebSocket (sur le même port) ---
const wss = new WebSocketServer({ server });

wss.on("connection", (ws) => {
  console.log("Navigateur connecté.");

  ws.on("message", (data) => {
    const msg = data.toString().trim(); // ex. "S0:90"
    const m = msg.match(/^S(\d+):(\d+)$/i);
    if (!m) return;

    const id = parseInt(m[1], 10);
    const angle = parseInt(m[2], 10);
    console.log(`Servo ${id} -> ${angle}`);

    // ======== BRANCHE ICI VOTRE CODE DU BRAS ========
    envoyerAuBras(id, angle);
    // ================================================

    ws.send(`servo ${id} -> ${angle}`); // confirmation (journal vert dans la page)
  });

  ws.on("close", () => console.log("Navigateur déconnecté."));
});

// --- À COMPLÉTER : envoie l'ordre au bras ---
// id    = numéro du servo (0 à 5)
// angle = position voulue (degrés)
// Remplace le contenu par votre code : port série vers la carte,
// connexion TCP vers l'ESP32, appel d'une de vos fonctions, etc.
function envoyerAuBras(id, angle) {
  // TODO : votre code ici.
  // Pour l'instant, on ne fait qu'afficher dans la console (voir ci-dessus).
}

server.listen(PORT, () => {
  console.log(`Serveur prêt. Ouvre http://localhost:${PORT}/ dans un navigateur.`);
});
