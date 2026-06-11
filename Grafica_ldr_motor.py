import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ── Modelo físico ─────────────────────────────────────────────────────────────
# Iluminancia (lux): 0 → oscuridad total, 1000 → luz brillante
lux = np.linspace(0, 1000, 500)

# Resistencia LDR: R_LDR = A / lux^gamma  (modelo estándar LDR)
# Parámetros típicos para LDR fotoresistor GL5528
A     = 32000
gamma = 0.7
R_LDR = A / (lux + 1) ** gamma       # +1 evita div/0 en lux=0
R_fija = 1000                         # 1 kΩ

# Divisor de voltaje → Vout (voltaje en base del transistor)
Vin   = 5.0
Vout  = Vin * R_fija / (R_LDR + R_fija)

# Transistor BJT: conduce si Vout > Vbe ≈ 0.7 V
Vbe   = 0.7
beta  = 80
Rb    = 1000  # resistencia implícita base (aprox)

# Corriente de base → colector → velocidad motor (RPM max ~4000 a 3V)
Ib    = np.maximum(0, (Vout - Vbe) / Rb) * 1000   # en mA
Ic    = beta * Ib                                   # mA
RPM_max = 4000
# Motor arranca cuando Ic > umbral (~5 mA)
umbral_Ic = 5
RPM   = np.where(Ic > umbral_Ic,
                 np.clip(RPM_max * (Ic - umbral_Ic) / (RPM_max * 0.015), 0, RPM_max),
                 0)
RPM   = np.clip(RPM, 0, RPM_max)

# Zonas
z1 = lux <= 100
z2 = (lux > 100) & (lux <= 400)
z3 = lux > 400

# ── Figura ────────────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 11), sharex=True)
fig.patch.set_facecolor('#F5F7FA')

MORADO = '#6A1B9A'
AZUL   = '#1565C0'
VERDE  = '#2E7D32'
NARANJ = '#E65100'
GRIS_F = '#ECEFF1'

Z_COLORS = ['#FFCDD2', '#FFF9C4', '#C8E6C9']
Z_LABELS = ['Poca luz\n(0–100 lux)', 'Luz moderada\n(100–400 lux)', 'Alta iluminación\n(400–1000 lux)']

def shade_zones(ax):
    ax.axvspan(0,   100,  alpha=0.25, color='#EF9A9A', zorder=0)
    ax.axvspan(100, 400,  alpha=0.20, color='#FFF176', zorder=0)
    ax.axvspan(400, 1000, alpha=0.20, color='#A5D6A7', zorder=0)
    ax.set_facecolor(GRIS_F)
    ax.grid(True, linestyle='--', linewidth=0.6, color='#CFD8DC', zorder=1)

# ─── Subplot 1: R_LDR vs Lux ─────────────────────────────────────────────────
shade_zones(ax1)
ax1.plot(lux, R_LDR / 1000, color=MORADO, linewidth=2.2, zorder=3)
ax1.set_ylabel('Resistencia LDR (kΩ)', fontsize=10, labelpad=6)
ax1.set_title('Resistencia LDR vs Iluminancia', fontsize=11, fontweight='bold', pad=8)
ax1.spines[['top','right']].set_visible(False)
ax1.set_ylim(0, R_LDR.max()/1000 * 1.05)

# ─── Subplot 2: Vout vs Lux ───────────────────────────────────────────────────
shade_zones(ax2)
ax2.plot(lux, Vout, color=AZUL, linewidth=2.2, zorder=3)
ax2.axhline(y=Vbe, color=NARANJ, linestyle=':', linewidth=1.5, zorder=2)
ax2.text(820, Vbe + 0.05, '$V_{BE}$ ≈ 0.7 V\n(umbral transistor)',
         color=NARANJ, fontsize=8, style='italic')
ax2.set_ylabel('$V_{out}$ divisor de voltaje (V)', fontsize=10, labelpad=6)
ax2.set_title('Voltaje de salida del divisor vs Iluminancia', fontsize=11, fontweight='bold', pad=8)
ax2.spines[['top','right']].set_visible(False)
ax2.set_ylim(0, 5.3)

# ─── Subplot 3: RPM vs Lux ────────────────────────────────────────────────────
shade_zones(ax3)
ax3.plot(lux, RPM, color=VERDE, linewidth=2.2, zorder=3)
ax3.fill_between(lux, RPM, alpha=0.12, color=VERDE, zorder=2)

# Punto de arranque del motor
idx_arr = np.argmax(RPM > 0)
if idx_arr > 0:
    ax3.annotate(f'Arranque del motor\n({lux[idx_arr]:.0f} lux, {RPM[idx_arr]:.0f} RPM)',
                 xy=(lux[idx_arr], RPM[idx_arr]),
                 xytext=(lux[idx_arr]+80, 400),
                 arrowprops=dict(arrowstyle='->', color='#37474F', lw=1.2),
                 fontsize=8, color='#37474F',
                 bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#B0BEC5'))

ax3.set_ylabel('Velocidad motor DC (RPM)', fontsize=10, labelpad=6)
ax3.set_xlabel('Iluminancia sobre el LDR (lux)', fontsize=10, labelpad=8)
ax3.set_title('Velocidad del motor DC (3V) vs Iluminancia', fontsize=11, fontweight='bold', pad=8)
ax3.spines[['top','right']].set_visible(False)
ax3.set_ylim(-50, RPM_max * 1.08)

# ─── Leyenda de zonas (compartida) ───────────────────────────────────────────
patches = [mpatches.Patch(color=c, alpha=0.5, label=l)
           for c, l in zip(['#EF9A9A','#FFF176','#A5D6A7'], Z_LABELS)]
fig.legend(handles=patches, loc='lower center', ncol=3,
           fontsize=9, framealpha=0.9, bbox_to_anchor=(0.5, -0.01))

fig.suptitle('Efecto de la Iluminancia sobre el LDR en el Control del Motor DC\n'
             'Circuito: Divisor de Voltaje + Transistor TIP31CG NPN',
             fontsize=12, fontweight='bold', y=1.01)

plt.tight_layout(pad=2.0)
plt.savefig('/mnt/user-data/outputs/Grafica_LDR_Motor.png',
            dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
print("Guardado.")
