# AquaSmart — Spécification d'implémentation pour Claude Code

> **Objectif de ce document** : servir de spécification complète et auto-suffisante pour implémenter le projet **AquaSmart** avec **Streamlit**. Ce document doit être lu intégralement par Claude Code avant tout codage.

---

## 0. Contexte du projet

**Pour qui** : étudiant en M2 Génie Informatique à l'Université Nangui Abrogoua (Abidjan, Côte d'Ivoire), projet du module d'analyse numérique avec un volet pratique pour les coopératives agricoles ivoiriennes.

**Pourquoi** : 40 à 60 % de l'eau d'irrigation est gaspillée en agriculture vivrière en Afrique de l'Ouest. AquaSmart calcule, à partir des conditions pédoclimatiques, le **volume d'eau optimal** et le **moment idéal** pour irriguer une parcelle.

**Quoi** : une application **Streamlit** qui :
1. Récupère la météo locale (API gratuite Open-Meteo).
2. Simule l'évolution de la teneur en eau du sol via l'**équation de Richards** (EDP non linéaire en 1D).
3. Recommande quand et combien irriguer.
4. Affiche les résultats sous forme de graphiques et de cartes.

**Périmètre académique** : ce projet doit faire la démonstration explicite des méthodes d'analyse numérique vues en cours (différences finies, Crank-Nicolson, algorithme de Thomas, Newton-Raphson/Picard, splines, Levenberg-Marquardt, Simpson). Le rendu de l'analyse numérique a la priorité sur les fonctionnalités produit.

---

## 1. Stack technique

### Dépendances obligatoires

```txt
# requirements.txt
streamlit>=1.36
numpy>=1.26
scipy>=1.12
pandas>=2.2
matplotlib>=3.8
plotly>=5.20
requests>=2.31
pydantic>=2.6
python-dotenv>=1.0
```

### Dépendances optionnelles (phases avancées)

```txt
folium>=0.16          # carte des parcelles
streamlit-folium>=0.20
pytest>=8.1           # tests
```

### Contraintes d'environnement

- **OS cible utilisateur** : Windows (Daouda code sur Windows).
- **Python** : 3.11 ou 3.12.
- **Pas de C/C++ à compiler** : tout doit fonctionner en `pip install` sans toolchain native (donc on évite les libs lourdes type `pysolar` compilée, `cython` custom, etc.).

---

## 2. Architecture des fichiers

```
aquasmart/
├── app.py                      # entrypoint Streamlit (multipages)
├── requirements.txt
├── .env.example                # OPENMETEO_BASE_URL, etc.
├── README.md
│
├── pages/
│   ├── 1_📊_Tableau_de_bord.py
│   ├── 2_💧_Simulation_hydrique.py
│   ├── 3_🌧️_Recommandation_irrigation.py
│   └── 4_⚙️_Calibration_sol.py
│
├── aquasmart/                  # package métier (réutilisable hors Streamlit)
│   ├── __init__.py
│   ├── config.py               # constantes physiques, paramètres par défaut
│   ├── models/
│   │   ├── __init__.py
│   │   ├── soil.py             # paramètres Van Genuchten + h(θ), K(θ)
│   │   ├── crop.py             # coefficients culturaux Kc
│   │   └── richards_solver.py  # CŒUR : solveur EDP de Richards 1D
│   ├── numerics/
│   │   ├── __init__.py
│   │   ├── thomas.py           # algo de Thomas (LU tridiagonal)
│   │   ├── picard.py           # itération de Picard pour non-linéarité
│   │   ├── splines.py          # splines cubiques pour météo
│   │   └── simpson.py          # intégration composée
│   ├── data/
│   │   ├── __init__.py
│   │   ├── openmeteo.py        # client API + cache SQLite
│   │   └── cache.py
│   ├── physics/
│   │   ├── __init__.py
│   │   ├── etp.py              # Penman-Monteith (FAO-56)
│   │   └── van_genuchten.py
│   ├── calibration/
│   │   ├── __init__.py
│   │   └── levenberg_marquardt.py
│   └── recommendation/
│       ├── __init__.py
│       └── irrigation_optimizer.py
│
└── tests/
    ├── test_thomas.py
    ├── test_richards_celia.py  # validation contre cas analytique de Celia
    ├── test_van_genuchten.py
    └── test_etp.py
```

**Règle** : la logique métier (`aquasmart/`) ne doit **jamais** importer `streamlit`. Streamlit ne sert que de couche de présentation. Cela garantit la testabilité et la réutilisabilité.

---

## 3. Cœur mathématique

### 3.1 Équation de Richards (1D verticale)

$$\frac{\partial \theta}{\partial t} = \frac{\partial}{\partial z}\left[K(\theta)\left(\frac{\partial h(\theta)}{\partial z} - 1\right)\right] - S(z, t)$$

Variables :
- `θ(z, t)` : teneur en eau volumique [m³/m³]
- `K(θ)` : conductivité hydraulique [m/s]
- `h(θ)` : potentiel matriciel [m]
- `S(z, t)` : extraction racinaire [s⁻¹]

### 3.2 Modèle de Van Genuchten – Mualem

```
Se(h) = (1 + |α h|^n)^(-m)            avec m = 1 - 1/n
θ(h)  = θr + (θs - θr) * Se
K(Se) = Ks * Se^L * (1 - (1 - Se^(1/m))^m)^2
```

Paramètres typiques (à mettre dans `aquasmart/config.py`) :

| Sol      | θr    | θs    | α (1/m) | n     | Ks (m/s)   |
|----------|-------|-------|---------|-------|------------|
| Sableux  | 0.045 | 0.43  | 14.5    | 2.68  | 8.25e-5    |
| Limoneux | 0.078 | 0.43  | 3.6     | 1.56  | 2.89e-6    |
| Argileux | 0.068 | 0.38  | 0.8     | 1.09  | 5.56e-7    |

### 3.3 Schéma numérique imposé (Crank-Nicolson + Picard + Thomas)

Discrétisation spatiale : différences finies centrées, maillage uniforme `dz`.
Discrétisation temporelle : **Crank-Nicolson** (θ-schéma avec θ = 0.5).
Linéarisation : **itération de Picard** (plus robuste que Newton sur Richards).
Système linéaire à chaque itération de Picard : matrice **tridiagonale** → **algorithme de Thomas** O(n).

#### Pseudocode du solveur (à implémenter dans `richards_solver.py`)

```
fonction solve_richards(theta_initial, dt, t_final, dz, conditions_limites, sol):
    theta ← theta_initial
    pour chaque pas de temps t:
        theta_old ← theta.copy()

        # itération de Picard pour la non-linéarité
        pour iter dans 0..max_iter:
            K_moy ← moyenne arithmétique de K(theta_picard) entre nœuds
            C ← capacité capillaire dθ/dh évaluée à theta_picard

            # construire matrice tridiagonale A (Crank-Nicolson)
            a, b, c, d ← assemble_tridiagonal(K_moy, C, dt, dz, theta_old, ...)

            # appliquer conditions limites (flux en haut, drainage libre en bas)
            appliquer_BC(a, b, c, d, conditions_limites)

            theta_new ← thomas_solve(a, b, c, d)   # O(n)

            si max|theta_new - theta_picard| < tol:
                break
            theta_picard ← theta_new

        theta ← theta_new
        stocker theta(t)

    retourner historique θ(z, t)
```

**Contrainte importante** : le code doit être **lisible et commenté en français**, avec les références aux méthodes du cours (« Crank-Nicolson, ordre 2 », « Thomas, complexité O(n) »).

### 3.4 Validation obligatoire (test scientifique)

Reproduire le cas test de **Celia, Bouloutas & Zarba (1990)** :
- Sol limoneux, colonne de 1 m, dz = 1 cm, dt = 60 s.
- h_initial = -10 m partout sauf surface (h = -0.75 m).
- Comparer le profil θ(z) à t = 1 jour aux valeurs publiées.
- Tolérance : erreur RMSE < 0.005 m³/m³.

→ ce test va dans `tests/test_richards_celia.py` et sert de **preuve scientifique** dans le rapport.

### 3.5 Évapotranspiration de référence (Penman-Monteith FAO-56)

Implémenter dans `physics/etp.py` la formule FAO-56 simplifiée. L'intégration journalière du rayonnement utilise **Simpson composée** sur les valeurs horaires (montre l'usage de la méthode de Simpson au prof).

---

## 4. UI Streamlit

### 4.1 Structure multipage

Streamlit gère le multipage automatiquement via le dossier `pages/`. Le fichier `app.py` est l'accueil.

### 4.2 Page d'accueil `app.py`

```python
import streamlit as st

st.set_page_config(
    page_title="AquaSmart",
    page_icon="💧",
    layout="wide",
)

st.title("💧 AquaSmart")
st.subheader("Système intelligent d'irrigation pour les petits producteurs")

st.markdown("""
Bienvenue sur **AquaSmart**, l'outil d'aide à la décision développé dans le cadre
du module d'analyse numérique du Master 2 Génie Informatique à l'UNA.

Choisissez une page dans le menu latéral pour commencer.
""")

# 4 cartes cliquables vers les pages
col1, col2, col3, col4 = st.columns(4)
# ... etc
```

### 4.3 Page Simulation hydrique (cœur démo)

Sidebar :
- Sélecteur de sol (sableux / limoneux / argileux / personnalisé).
- Profondeur du sol (slider 0.5 – 3 m).
- Pas spatial dz (slider 0.5 – 5 cm).
- Pas temporel dt (slider 10 – 600 s).
- Durée de simulation (slider 1 – 30 jours).
- Conditions initiales (uniforme ou profil personnalisé).
- Bouton « Lancer la simulation ».

Zone principale :
- **Onglet 1 — Profil θ(z, t)** : heatmap Plotly (z en y, t en x, couleur = θ).
- **Onglet 2 — Évolution temporelle** : courbes θ à plusieurs profondeurs.
- **Onglet 3 — Bilan hydrique** : entrées (pluie, irrigation) vs sorties (ETP, drainage).
- **Onglet 4 — Diagnostic numérique** : convergence Picard, nombre d'itérations, conditionnement de la matrice.

L'onglet 4 est crucial pour la soutenance : il prouve que le solveur fonctionne correctement.

### 4.4 Page Recommandation d'irrigation

- Saisie GPS de la parcelle (lat/lon ou clic carte folium).
- Choix de la culture (cacao, manioc, igname, riz pluvial, maïs).
- Récupération météo Open-Meteo (next 7 days).
- Lancement simulation prévisionnelle 72 h.
- Affichage : **« Irriguez X litres dans Y heures »** + courbe prédite.

### 4.5 Page Calibration de sol

- Upload CSV de couples (h, θ) mesurés.
- Lancement Levenberg-Marquardt sur Van Genuchten.
- Affichage paramètres ajustés + courbe vs points + RMSE.

---

## 5. Phases d'implémentation (mappées sur les livrables)

> Claude Code doit implémenter dans cet ordre. Une phase ne démarre que si la précédente passe ses tests.

### Phase 1 — Fondations numériques (3 semaines équivalent)

**Livrables** :
- L1.1 : `aquasmart/numerics/thomas.py` + test (`test_thomas.py`) avec cas validé manuellement.
- L1.2 : `aquasmart/physics/van_genuchten.py` + test (3 sols typés vérifiés contre tableau).
- L1.3 : `aquasmart/models/richards_solver.py` (Crank-Nicolson + Picard + Thomas).
- L1.4 : `tests/test_richards_celia.py` qui PASSE.

**Critère d'acceptation phase 1** :
```
pytest tests/ -v
# tous verts, dont test_richards_celia.py avec RMSE < 0.005
```

### Phase 2 — Données et calibration (2 semaines équivalent)

**Livrables** :
- L2.1 : `aquasmart/data/openmeteo.py` avec cache SQLite (`cache.py`).
- L2.2 : `aquasmart/physics/etp.py` (Penman-Monteith + Simpson).
- L2.3 : `aquasmart/calibration/levenberg_marquardt.py` (utiliser `scipy.optimize.least_squares` avec `method='lm'`).

**Critère** : ETP journalière calculée pour Abidjan en saison sèche cohérente avec valeurs FAO (4–6 mm/j).

### Phase 3 — Moteur de recommandation (2 semaines équivalent)

**Livrables** :
- L3.1 : `aquasmart/models/crop.py` (Kc par culture, profondeur racinaire).
- L3.2 : `aquasmart/recommendation/irrigation_optimizer.py` :

```
fonction recommander_irrigation(parcelle, meteo_72h, sol, culture):
    # simuler 3 scénarios : pas d'irrigation, irrigation à h=12, irrigation à h=24
    # pour chacun, calculer stress hydrique cumulé sur 72h
    # retourner le scénario minimisant stress sous contrainte coût eau
```

**Critère** : la fonction renvoie une recommandation cohérente sur 3 jeux de tests synthétiques (saison sèche, saison des pluies, transition).

### Phase 4 — UI Streamlit (3 semaines équivalent)

**Livrables** :
- L4.1 : `app.py` + page d'accueil propre.
- L4.2 : `pages/2_💧_Simulation_hydrique.py` complète (4 onglets).
- L4.3 : `pages/3_🌧️_Recommandation_irrigation.py` avec carte folium.
- L4.4 : `pages/4_⚙️_Calibration_sol.py`.
- L4.5 : `pages/1_📊_Tableau_de_bord.py` (synthèse, KPIs).

**Critère** : `streamlit run app.py` démarre, les 4 pages fonctionnent, aucune exception affichée à l'utilisateur.

### Phase 5 — Validation et documentation (2 semaines équivalent)

- L5.1 : `README.md` complet (installation, usage, architecture).
- L5.2 : Notebook de validation `notebooks/validation_celia.ipynb`.
- L5.3 : Captures d'écran dans `docs/screenshots/`.
- L5.4 : Section dans le README expliquant **chaque méthode d'analyse numérique utilisée** avec référence au cours.

---

## 6. Tests

### Stratégie

- `pytest` en racine.
- Tests unitaires pour chaque module `numerics/` et `physics/`.
- Test d'intégration `test_richards_celia.py` (référence scientifique).
- **Pas de test Streamlit** (UI testée à la main avec captures).

### Exemples de tests à implémenter

```python
# tests/test_thomas.py
import numpy as np
from aquasmart.numerics.thomas import thomas_solve

def test_thomas_systeme_simple():
    """Système 3x3 résolu à la main et vérifié."""
    a = np.array([0, -1, -1], dtype=float)        # sous-diagonale
    b = np.array([2, 2, 2], dtype=float)          # diagonale
    c = np.array([-1, -1, 0], dtype=float)        # sur-diagonale
    d = np.array([1, 0, 1], dtype=float)
    x = thomas_solve(a, b, c, d)
    np.testing.assert_allclose(x, [1.0, 1.0, 1.0], rtol=1e-12)

def test_thomas_vs_numpy():
    """Comparaison sur système aléatoire 100x100."""
    n = 100
    rng = np.random.default_rng(42)
    # ... construire matrice tridiagonale dominante diagonale
    # comparer x_thomas avec np.linalg.solve
```

---

## 7. Conventions de code

- **Langue** : commentaires, docstrings et noms de variables explicatifs en **français**.
- **Style** : PEP-8, formatage `black` (88 colonnes).
- **Type hints** partout dans `aquasmart/` (`numpy.typing` pour les arrays).
- **Docstrings format Google** (Args, Returns, Raises, References).
- **Pas de print** dans le code métier — utiliser `logging` ou retourner les diagnostics.

Exemple de docstring attendue :

```python
def thomas_solve(a, b, c, d):
    """Résout un système tridiagonal Tx = d par l'algorithme de Thomas.

    L'algorithme de Thomas est une variante optimisée de la décomposition LU
    pour matrices tridiagonales, de complexité O(n) au lieu de O(n³).

    Args:
        a: sous-diagonale (longueur n, a[0] ignoré).
        b: diagonale principale (longueur n).
        c: sur-diagonale (longueur n, c[n-1] ignoré).
        d: second membre (longueur n).

    Returns:
        x: solution du système Tx = d (longueur n).

    References:
        Thomas, L. H. (1949). Elliptic Problems in Linear Differential
        Equations over a Network. Watson Sci. Comput. Lab Report.

    Voir aussi cours d'analyse numérique, chapitre "Systèmes linéaires".
    """
```

---

## 8. Critères d'acceptation finaux

Le projet est **prêt à être présenté** quand :

- [ ] `pytest` est tout vert (au moins 15 tests).
- [ ] Le test de Celia passe avec RMSE < 0.005.
- [ ] `streamlit run app.py` lance les 4 pages sans erreur.
- [ ] Le README explique **chaque** méthode d'analyse numérique utilisée.
- [ ] Une démo « clic-clic » de 5 minutes raconte une histoire cohérente : choix sol → simulation → recommandation.
- [ ] Le rapport scientifique (séparé) reproduit le test de Celia avec graphique.

---

## 9. Démarrage rapide pour Claude Code

```bash
# 1. créer l'arborescence et les fichiers vides
# 2. installer les deps
pip install -r requirements.txt

# 3. implémenter dans cet ordre :
#    a) aquasmart/numerics/thomas.py     + tests
#    b) aquasmart/physics/van_genuchten.py + tests
#    c) aquasmart/models/richards_solver.py + test Celia
#    d) aquasmart/data/openmeteo.py
#    e) pages Streamlit

# 4. à chaque étape :
pytest tests/ -v
streamlit run app.py
```

**Première commande à donner à Claude Code** :

> « Implémente la Phase 1 d'AquaSmart en suivant `01_AquaSmart_SPEC.md`. Crée d'abord l'arborescence, puis `thomas.py` avec ses tests, puis `van_genuchten.py`, puis `richards_solver.py`. Termine par `tests/test_richards_celia.py` qui doit passer. Ne commence pas la Phase 2 tant que tous les tests ne sont pas verts. »

---

## 10. Pièges connus à éviter

1. **Crank-Nicolson sur Richards peut osciller** sur sols très secs → prévoir un fallback Euler implicite.
2. **L'API Open-Meteo a un rate limit** (10 000 requêtes/jour). Toujours passer par le cache SQLite.
3. **Streamlit recharge tout le script à chaque interaction** → utiliser `@st.cache_data` pour les calculs lourds (notamment la simulation Richards).
4. **Encodage Windows** : ouvrir tous les fichiers avec `encoding='utf-8'` explicite (Daouda est sur Windows).
5. **Caractères Unicode dans les noms de fichiers de pages** (`📊`) : OK avec Streamlit récent, mais éviter dans les noms de modules Python.

---

*Fin de la spécification AquaSmart. Document destiné à Claude Code, à conserver dans la racine du projet.*
