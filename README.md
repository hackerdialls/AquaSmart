# AquaSmart — Systeme intelligent d'irrigation

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.36-FF4B4B?logo=streamlit&logoColor=white)
![Numerique](https://img.shields.io/badge/Analyse_Numerique-7_methodes-0077B6)
![License](https://img.shields.io/badge/License-MIT-green)

> **Master 2 Genie Informatique — Analyse Numerique et Applications**  
> Universite Nangui Abrogoua, Abidjan, Cote d'Ivoire — 2025–2026  
> Auteur : **Daouda Diallo**

---

## Le probleme

**40 a 60 % de l'eau d'irrigation est gaspillee** en agriculture vivriere en Afrique de l'Ouest.
Les agriculteurs irriguent au feeling, sans connaitre l'etat hydrique reel de leur sol.

## La solution

AquaSmart simule numeriquement l'infiltration de l'eau dans le sol (equation de Richards 1D),
predit l'etat hydrique a 72h grace aux donnees meteo Open-Meteo, et recommande le moment
optimal et le volume exact pour irriguer.

---

## Demo rapide

```bash
git clone https://github.com/ton-username/AquaSmart.git
cd AquaSmart
pip install -r requirements.txt
streamlit run app.py
```

---

## Modules

| Page | Contenu |
|------|---------|
| **Tableau de bord** | Jauge hydrique temps reel, courbe de retention Van Genuchten, KPIs pedologiques |
| **Simulation hydrique** | Solveur EDP Richards — Crank-Nicolson + Picard + Thomas. Heatmap theta(z,t) |
| **Recommandation** | Prevision 72h Open-Meteo. Comparaison 3 scenarios. Resultat en langage agricole |
| **Calibration sol** | Ajustement Van Genuchten par Levenberg-Marquardt sur donnees mesurees terrain |

---

## Methodes d'analyse numerique implementees from scratch

| Methode | Fichier | Complexite |
|---------|---------|-----------|
| Crank-Nicolson (theta=0.5) | `richards_solver.py` | O(2) en temps |
| Algorithme de Thomas | `thomas.py` | **O(n)** |
| Iteration de Picard | `picard.py` | Convergence quadratique |
| Van Genuchten–Mualem | `van_genuchten.py` | Modele sol non lineaire |
| Simpson composee | `simpson.py` | **O(h^4)** |
| Penman-Monteith FAO-56 | `etp.py` | ETP de reference |
| Levenberg-Marquardt | `levenberg_marquardt.py` | Moindres carres non lineaires |

---

## Architecture

```
AquaSmart/
├── app.py                          # Landing page
├── pages/
│   ├── 1_Tableau_de_bord.py
│   ├── 2_Simulation_hydrique.py
│   ├── 3_Recommandation_irrigation.py
│   └── 4_Calibration_sol.py
├── aquasmart/
│   ├── numerics/      # thomas, picard, simpson, splines
│   ├── physics/       # van_genuchten, etp
│   ├── models/        # richards_solver
│   ├── data/          # openmeteo (API + cache)
│   ├── calibration/   # levenberg_marquardt
│   └── recommendation/# irrigation_optimizer
├── tests/             # pytest — 4 suites de tests
├── .streamlit/
│   └── config.toml    # Theme bleu sombre
└── requirements.txt
```

---

## Tests

```bash
pytest tests/ -v
```

| Suite | Ce qui est verifie |
|-------|--------------------|
| `test_thomas.py` | Systeme 3x3 exact, comparaison numpy 100x100 |
| `test_van_genuchten.py` | Monotonie K(theta), signe de h, K(thetaS) approx Ks |
| `test_richards_celia.py` | Coherence physique, conservation de masse, convergence Picard |
| `test_etp.py` | ETP dans [3, 8] mm/j Abidjan, ordre 4 Simpson |

---

## Contexte academique

Projet realise dans le cadre du module **Analyse Numerique et Applications** du M2 GI,
encadre par le corps enseignant de l'UNA Abidjan. Toutes les methodes numeriques sont
implementees from scratch sans utiliser de solveurs boite noire, conformement au cahier
des charges academique.

---

*Daouda Diallo — daou.diall227@gmail.com*
