"""AquaSmart — Landing page premium."""

import streamlit as st

st.set_page_config(
    page_title="AquaSmart · Irrigation Intelligente",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Hero ── */
.hero {
    background: linear-gradient(135deg, #0A0E1A 0%, #0D1B2A 40%, #023E8A 100%);
    padding: 80px 60px 60px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at 70% 50%, rgba(0,119,182,0.15) 0%, transparent 60%);
    animation: pulse 6s ease-in-out infinite;
}
@keyframes pulse { 0%,100%{opacity:.6} 50%{opacity:1} }

.badge {
    display: inline-block;
    background: rgba(0,180,216,0.15);
    border: 1px solid rgba(0,180,216,0.4);
    color: #00B4D8;
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 24px;
}
.hero-title {
    font-size: 72px;
    font-weight: 900;
    line-height: 1.05;
    background: linear-gradient(135deg, #FFFFFF 0%, #90E0EF 60%, #00B4D8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 20px;
}
.hero-sub {
    font-size: 20px;
    color: rgba(232,244,253,0.7);
    max-width: 580px;
    line-height: 1.6;
    margin-bottom: 40px;
}
.hero-stats {
    display: flex;
    gap: 48px;
    margin-top: 48px;
    padding-top: 48px;
    border-top: 1px solid rgba(255,255,255,0.08);
}
.stat { text-align: left; }
.stat-num {
    font-size: 42px;
    font-weight: 800;
    color: #00B4D8;
    line-height: 1;
}
.stat-label {
    font-size: 13px;
    color: rgba(232,244,253,0.5);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ── Cards ── */
.cards-section { padding: 60px; background: #0A0E1A; }
.section-title {
    font-size: 36px; font-weight: 700; color: #E8F4FD;
    margin-bottom: 8px;
}
.section-sub {
    font-size: 16px; color: rgba(232,244,253,0.5);
    margin-bottom: 40px;
}
.cards-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
}
.card {
    background: linear-gradient(145deg, #0D1B2A, #0A1628);
    border: 1px solid rgba(0,119,182,0.2);
    border-radius: 16px;
    padding: 28px;
    transition: all 0.3s ease;
    cursor: pointer;
    position: relative;
    overflow: hidden;
}
.card::after {
    content: '';
    position: absolute; bottom: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #0077B6, #00B4D8);
    transform: scaleX(0); transition: transform 0.3s ease;
    transform-origin: left;
}
.card:hover { border-color: rgba(0,180,216,0.5); transform: translateY(-4px);
    box-shadow: 0 20px 40px rgba(0,119,182,0.2); }
.card:hover::after { transform: scaleX(1); }
.card-icon { font-size: 36px; margin-bottom: 16px; }
.card-title { font-size: 18px; font-weight: 700; color: #E8F4FD; margin-bottom: 8px; }
.card-desc { font-size: 14px; color: rgba(232,244,253,0.55); line-height: 1.6; }

/* ── Methods ── */
.methods-section {
    padding: 60px;
    background: linear-gradient(180deg, #0D1B2A 0%, #0A0E1A 100%);
}
.method-tag {
    display: inline-block;
    background: rgba(0,119,182,0.12);
    border: 1px solid rgba(0,119,182,0.3);
    color: #00B4D8;
    padding: 8px 16px; border-radius: 8px;
    font-size: 13px; font-weight: 600;
    margin: 6px;
}

/* ── Footer ── */
.footer {
    padding: 40px 60px;
    background: #050810;
    border-top: 1px solid rgba(255,255,255,0.06);
    display: flex; justify-content: space-between; align-items: center;
}
.footer-left { color: rgba(232,244,253,0.4); font-size: 14px; }
.footer-right { display: flex; gap: 20px; }
.footer-link {
    color: rgba(0,180,216,0.7); font-size: 14px;
    text-decoration: none; transition: color 0.2s;
}

/* ── CTA Button ── */
.cta-row { display: flex; gap: 16px; margin-top: 16px; }
.cta-btn {
    background: linear-gradient(135deg, #0077B6, #00B4D8);
    color: white; border: none; padding: 14px 32px;
    border-radius: 12px; font-size: 16px; font-weight: 700;
    cursor: pointer; text-decoration: none;
    transition: all 0.3s ease;
    box-shadow: 0 8px 24px rgba(0,119,182,0.4);
}
.cta-outline {
    background: transparent;
    border: 2px solid rgba(0,180,216,0.4);
    color: #00B4D8; padding: 14px 32px;
    border-radius: 12px; font-size: 16px; font-weight: 600;
    cursor: pointer; text-decoration: none;
}
</style>

<!-- HERO -->
<div class="hero">
  <div class="badge">⚗️ Analyse Numérique · M2 Génie Informatique · UNA Abidjan</div>
  <h1 class="hero-title">AquaSmart</h1>
  <p class="hero-sub">
    Système intelligent d'irrigation basé sur la simulation numérique de l'équation
    de Richards. Réduit le gaspillage d'eau agricole de <strong style="color:#00B4D8">40 à 60 %</strong>
    en Afrique de l'Ouest.
  </p>
  <div class="cta-row">
    <span class="cta-btn">💧 Lancer la simulation</span>
    <span class="cta-outline">📄 Documentation</span>
  </div>
  <div class="hero-stats">
    <div class="stat">
      <div class="stat-num">7</div>
      <div class="stat-label">Méthodes numériques</div>
    </div>
    <div class="stat">
      <div class="stat-num">-60%</div>
      <div class="stat-label">Réduction gaspillage eau</div>
    </div>
    <div class="stat">
      <div class="stat-num">O(n)</div>
      <div class="stat-label">Algorithme de Thomas</div>
    </div>
    <div class="stat">
      <div class="stat-num">1D</div>
      <div class="stat-label">Solveur EDP Richards</div>
    </div>
  </div>
</div>

<!-- PAGES -->
<div class="cards-section">
  <div class="section-title">Modules de l'application</div>
  <div class="section-sub">4 pages interactives — de la simulation physique à la recommandation terrain</div>
  <div class="cards-grid">
    <div class="card">
      <div class="card-icon">📊</div>
      <div class="card-title">Tableau de bord</div>
      <div class="card-desc">Jauge hydrique temps réel, courbe de rétention Van Genuchten, KPIs pédologiques.</div>
    </div>
    <div class="card">
      <div class="card-icon">💧</div>
      <div class="card-title">Simulation hydrique</div>
      <div class="card-desc">Solveur EDP de Richards — Crank-Nicolson + Picard + Thomas. Heatmap θ(z,t).</div>
    </div>
    <div class="card">
      <div class="card-icon">🌧️</div>
      <div class="card-title">Recommandation</div>
      <div class="card-desc">Prévision 72h Open-Meteo. Optimisation de 3 scénarios. Résultat en langage agricole.</div>
    </div>
    <div class="card">
      <div class="card-icon">⚙️</div>
      <div class="card-title">Calibration sol</div>
      <div class="card-desc">Ajustement Van Genuchten par Levenberg-Marquardt sur données mesurées terrain.</div>
    </div>
  </div>
</div>

<!-- MÉTHODES NUMÉRIQUES -->
<div class="methods-section">
  <div class="section-title">Méthodes d'analyse numérique</div>
  <div class="section-sub">Chaque méthode est implémentée from scratch et validée par des tests unitaires</div>
  <div style="margin-top: 24px;">
    <span class="method-tag">∂θ/∂t Richards 1D</span>
    <span class="method-tag">Crank-Nicolson O(2)</span>
    <span class="method-tag">Thomas O(n)</span>
    <span class="method-tag">Picard point fixe</span>
    <span class="method-tag">Van Genuchten–Mualem</span>
    <span class="method-tag">Simpson composée O(4)</span>
    <span class="method-tag">Levenberg-Marquardt</span>
    <span class="method-tag">Splines cubiques</span>
    <span class="method-tag">Penman-Monteith FAO-56</span>
  </div>
</div>

<!-- FOOTER -->
<div class="footer">
  <div class="footer-left">
    <strong style="color:#00B4D8">AquaSmart</strong> · Daouda Diallo · M2 GI, Université Nangui Abrogoua · 2025–2026
  </div>
  <div class="footer-right">
    <span class="footer-link">GitHub</span>
    <span class="footer-link">LinkedIn</span>
    <span class="footer-link">Open-Meteo API</span>
  </div>
</div>
""", unsafe_allow_html=True)
