[English](README.md)

# YouTube channel

Un plugin Claude Code qui fabrique de courtes vidéos de démonstration pour vos projets et les met en ligne sur votre chaîne YouTube.

Deux skills, utilisables l'une après l'autre ou séparément :

- **youtube-video-maker** fabrique les vidéos : il enregistre une interface web ou compose un diaporama à partir de vos photos et captures d'écran, ajoute une voix off de synthèse et des sous-titres, et vous rend des fichiers MP4. Il ne publie rien.
- **youtube-studio-publisher** les met en ligne : il pilote YouTube Studio dans votre propre Chrome déjà connecté (inventaire, envoi en brouillon, titre, description, playlist, écran de fin, commentaire épinglé), puis ajoute les liens vers les playlists sur vos sites. Rien n'est publié sans votre accord écrit.

Réalisé par [Crystal Trois](https://crystal-trois.com), cabinet de conseil en transformation par l'IA, qui accompagne fonds d'investissement, dirigeants et comités exécutifs.

Nos autres réalisations :

- [Ideat-IA](https://ideat-ia.com) : aide à la décision par un collège d'experts joués par plusieurs modèles d'IA
- [Partie adverse](https://partie-adverse.com) : préparer un règlement amiable, avec des IA qui confrontent les deux côtés d'un litige
- [Accessibility Sentinel](https://accessibility-sentinel.com) : recherche et audits d'accessibilité numérique (RGAA et WCAG)
- [Tradeshow Video Player](https://video-player.crystal-trois.com) : lecteur vidéo autonome pour salons, musées et accueils
- [Listen AI Pro](https://listen-ai-pro.com) : transcription de réunions avec l'IA de votre choix

## Prérequis

- Claude Code (application de bureau ou terminal).
- Python 3 avec Playwright : `pip install playwright`, puis `playwright install chromium`.
- `ffmpeg` et `ffprobe` dans votre PATH.
- Un service de synthèse vocale de votre choix. Le plugin n'en fournit aucun : vous complétez une petite fonction (voir plus bas).
- Google Chrome, et une chaîne YouTube que vous administrez.

## Installation

```bash
claude plugin marketplace add Crystal-Trois/youtube-channel
```

```bash
claude plugin install youtube-channel@youtube-channel
```

Ouvrez ensuite une nouvelle session et demandez par exemple :

> Fais une vidéo de démo d'une minute de mon interface web, avec une voix off

> Mets mes vidéos sur ma chaîne YouTube et range-les dans une playlist

## La voix

Ouvrez `skills/youtube-video-maker/scripts/tts.py` et écrivez le corps de `synth(text, outfile)` pour le service vocal que vous utilisez (API en ligne, moteur local, outil en ligne de commande). Lisez les clés dans une variable d'environnement. N'écrivez jamais une clé dans un fichier ni dans un dépôt. Claude peut le faire avec vous la première fois.

## Comment ça marche

1. Vous validez la liste des vidéos, puis le texte de la voix off (une phrase courte par ligne, qui décrit ce qu'on voit à l'écran).
2. Un fichier audio par phrase est généré et mesuré ; l'enregistrement attend chaque phrase, donc l'image et la voix restent synchronisées.
3. L'audio est placé sur la vidéo à l'instant de chaque phrase. Les sous-titres sont dessinés dans l'image.
4. Pour l'envoi, vous lancez un Chrome dédié avec le script `skills/youtube-studio-publisher/scripts/launch_chrome.ps1` et vous vous connectez vous-même à votre chaîne. Claude pilote ensuite cette fenêtre.

## À savoir

- **Le contenu public, c'est vous qui le décidez.** Les envois sont des brouillons ou en privé. Le plugin ne rend rien public et ne supprime rien sans votre accord écrit pour la liste exacte présentée.
- **Identifiants.** Claude ne saisit jamais votre mot de passe ni votre code de vérification. Vous vous connectez vous-même dans la fenêtre Chrome.
- **Données de démonstration seulement.** Enregistrez sur un serveur local ou de test, avec des données fictives. Contrôlez les images avant de publier.
- YouTube limite le nombre d'envois par jour. Si la limite est atteinte, le script s'arrête ; reprenez le lendemain.
- L'automatisation de Studio dépend de la structure de ses pages, que YouTube modifie de temps en temps. L'éditeur d'écran de fin est l'étape la plus fragile. Si un bouton est introuvable, Claude prend une capture d'écran et vous le dit.
- Vous êtes responsable de ce que vous publiez et du respect des conditions de YouTube et de votre service vocal.

## Mise à jour

```bash
claude plugin marketplace update youtube-channel
```

```bash
claude plugin update youtube-channel@youtube-channel
```

## Confidentialité

Le plugin ne contient aucune donnée personnelle, aucune clé et aucune liste de services. Vos fichiers restent sur votre machine. Les seuls textes qui en sortent sont ceux que vous envoyez au service vocal configuré, et ce que Chrome envoie à YouTube.

## Licence

MIT
