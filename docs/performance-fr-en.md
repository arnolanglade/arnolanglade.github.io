# Performance Hugo FR/EN

Base : `84d5870` (SEO fusionné dans main), puis `79694d6` (newsletter). Les changements newsletter ont été repris sans modifier son worktree. Le composant de formulaire est identique à celui du fil newsletter. Les articles et la page newsletter le rendent une seule fois ; les identifiants viennent de la page newsletter localisée.

## Mesures

Octets locaux transférés dans Chrome, en Kio (1 Kio = 1 024 octets), en-têtes HTTP inclus. Chaque cellule indique avant → après. Cache vidé avant la mesure à froid ; navigation répétée vers la même page avec cache conservé pour la mesure à chaud. Serveur local avec gzip pour HTML/CSS/JS, cache de 1 h pour les ressources et HTML sans cache. Les requêtes externes sont exclues des totaux. Chrome à DPR 1, fenêtres 1440 × 900 et 390 × 844. Les volumes dépendent du chargement différé et du navigateur.

| Page | 1440 à froid | 1440 à chaud | 390 à froid | 390 à chaud |
|---|---:|---:|---:|---:|
| Accueil EN | 1217.7 → 409.6 | 46.1 → 15.0 | 1217.7 → 257.1 | 46.1 → 15.0 |
| Accueil FR | 1217.9 → 409.7 | 46.3 → 15.1 | 1217.9 → 257.2 | 46.3 → 15.1 |
| Blog EN | 1492.7 → 407.4 | 45.7 → 15.0 | 1492.7 → 257.1 | 45.7 → 15.0 |
| Blog FR | 1338.0 → 416.6 | 45.7 → 15.0 | 1338.0 → 257.1 | 45.7 → 15.0 |
| Article EN | 789.5 → 260.1 | 46.2 → 15.0 | 789.5 → 238.0 | 46.2 → 15.0 |
| Article FR | 789.9 → 260.4 | 46.6 → 15.4 | 789.9 → 238.4 | 46.6 → 15.4 |
| Conférence EN | 143.7 → 252.7 | 43.9 → 11.9 | 143.7 → 227.6 | 43.9 → 11.9 |
| Conférence FR | 143.9 → 252.8 | 44.1 → 12.0 | 143.9 → 227.7 | 44.1 → 12.0 |
| Newsletter EN | 335.7 → 279.6 | 43.5 → 12.0 | 335.7 → 271.5 | 43.5 → 12.0 |
| Newsletter FR | 335.9 → 279.8 | 43.7 → 12.1 | 335.9 → 271.7 | 43.7 → 12.1 |

### Ressources

| Élément | Avant | Après |
|---|---:|---:|
| HTML accueil brut | 292 620 o | 59 698 o |
| HTML accueil gzip | 47 001 o | 15 105 o |
| CSS brut | 237 495 o intégré | 233 765 o externe |
| CSS gzip | 32 777 o isolé | 32 718 o |
| Portrait WebP généré, taille brute | 560 144 o (1052 × 1403) | 26 448 o (460 × 614) |

Le JPEG original du portrait reste à 2 343 001 o. Les variantes 240 et 920 px font respectivement 9 340 et 88 242 o. Le CSS intégré profite de la compression de l’HTML : ne pas additionner son gzip isolé au gzip de l’HTML initial. Après navigation, le CSS fingerprinté est réutilisé depuis le cache. Les fichiers Inter TTF originaux sont conservés ; les versions WOFF2 complètes servent de repli aux variantes courantes. Les chemins des polices auparavant invalides ont été corrigés : la version initiale ne chargeait pas Inter dans Chrome, ce qui explique une partie du coût des polices après modification.

## Vérifications et limites

- Build Hugo 0.172.4 de production réussi avec minification. Avertissements de dépréciation Sass des imports Bootstrap existants.
- Accueil, blog, article, conférence et newsletter vérifiés en FR/EN sur mobile et desktop. Aucun débordement horizontal constaté. Comparaison visuelle du portrait sur accueil desktop et de l’article mobile ; cadrage conservé.
- Vérification des chemins des images et variantes dans le HTML généré. SVG et PNG de schémas conservés ; GIF et formats hors du traitement restent intacts. Les images de partage SEO restent en JPEG 1200 × 630.
- Un formulaire rendu sur les articles et la page newsletter : un seul script EmailOctopus, identifiant de la langue attendue, réponse HTTP 200 et formulaire présent dans le DOM. Aucun envoi effectué.
- Script Umami conservé en production ; son URL répond HTTP 200 à une requête HEAD. Le suivi a été bloqué dans Chrome pendant les mesures pour éviter les visites de test. GetInsights supprimé.
- Le serveur local simule gzip et le cache ; les en-têtes et performances du déploiement réel restent à confirmer. Les ressources tierces et leurs sous-requêtes (dont reCAPTCHA) ne sont pas incluses dans les volumes du tableau. Aucune publication.
