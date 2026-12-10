# Interface web + serveur Node pour le bras motorisé

Interface à 6 sliders (une par servo) qui envoie les ordres à un serveur Node
en WebSocket. Le serveur reçoit les ordres et les transmet à votre code du bras.

## Contenu
- `index.html` : la page de contrôle (sliders, IP/port, presets, journal).
- `server.js`  : le serveur Node (sert la page + serveur WebSocket).
- `package.json` : la dépendance (`ws`).

## Prérequis
- Node.js installé (https://nodejs.org). Vérifier : `node --version`.

## Lancement
Dans ce dossier, en ligne de commande :

```
npm install
node server.js
```

Puis ouvrir dans un navigateur : http://localhost:8080/

Cliquer sur **Connect** (le voyant passe au vert), puis bouger les sliders.
Chaque mouvement envoie un message `S<id>:<angle>` (ex. `S0:90`).

## Brancher votre bras
Tout passe par une seule fonction à compléter dans `server.js` :

```js
function envoyerAuBras(id, angle) {
  // id    = numéro du servo (0 à 5)
  // angle = position voulue (degrés)
  // Votre code ici : port série, TCP vers l'ESP32, etc.
}
```

Pour l'instant, elle ne fait qu'afficher les ordres dans la console.
Remplacez son contenu par votre code existant.

## Depuis un autre appareil
Si vous ouvrez la page depuis un autre appareil du même réseau, remplacez
`localhost` par l'adresse IP de la machine qui exécute `node server.js`.
Le port reste 8080.
