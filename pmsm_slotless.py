import math
import femm
import os
os.makedirs("results", exist_ok=True)


def kutupsal(r, aci_derece):
    a = math.radians(aci_derece)
    return (r * math.cos(a), r * math.sin(a))


def cember(r, maxseg):
    femm.mi_addnode(r, 0)
    femm.mi_addnode(-r, 0)
    femm.mi_addarc(r, 0, -r, 0, 180, maxseg)
    femm.mi_addarc(-r, 0, r, 0, 180, maxseg)


def etiket(x, y, malzeme, mesh_otomatik=1, mesh_boyut=0, magdir=0):
    femm.mi_addblocklabel(x, y)
    femm.mi_selectlabel(x, y)
    femm.mi_setblockprop(malzeme, mesh_otomatik, mesh_boyut, "<None>", magdir, 0, 0)
    femm.mi_clearselected()


# ================= SLOTLESS STATOR (mm) =================
R_si  = 30.0            # stator bore (sargının iç yüzeyi)
t_w   = 3.0             # sargı kalınlığı (winding thickness)
t_y   = 8.0             # yoke kalınlığı
R_yi  = R_si + t_w      # yoke iç yarıçapı (33 mm)
R_so  = R_yi + t_y      # stator dış yarıçapı (41 mm)
L_stk = 50.0

femm.openfemm()
femm.newdocument(0)
femm.mi_probdef(0, "millimeters", "planar", 1e-8, L_stk, 30)
for m in ("Air", "Copper", "M-19 Steel", "NdFeB 40 MGOe"):
    femm.mi_getmaterial(m)

cember(R_so, 2)
cember(R_yi, 1)
cember(R_si, 1)

femm.mi_addboundprop("A0", 0, 0, 0, 0, 0, 0, 0, 0, 0)
for (x, y) in [(0, R_so), (0, -R_so)]:
    femm.mi_selectarcsegment(x, y)
    femm.mi_setarcsegmentprop(2, "A0", 0, 0)
    femm.mi_clearselected()

etiket((R_yi + R_so) / 2, 0, "M-19 Steel")   # stator yoke
etiket((R_si + R_yi) / 2, 0, "Copper")       # air-gap winding (akımsız)
etiket(0, 0, "Air")                          # mil deliği

# ================= ROTOR (öncekiyle aynı) =================
P, g, h_m, R_sh, alpha_m = 10, 1.0, 3.0, 10.0, 0.8
R_r  = R_si - g
R_ri = R_r - h_m
pole_pitch = 360.0 / P
a_m = alpha_m * pole_pitch / 2

for k in range(P):
    th, th_next = k * pole_pitch, (k + 1) * pole_pitch
    m_out_l  = kutupsal(R_r,  th - a_m)
    m_out_r  = kutupsal(R_r,  th + a_m)
    m_in_l   = kutupsal(R_ri, th - a_m)
    m_in_r   = kutupsal(R_ri, th + a_m)
    nxt_in_l = kutupsal(R_ri, th_next - a_m)
    for p in (m_out_l, m_out_r, m_in_l, m_in_r, nxt_in_l):
        femm.mi_addnode(*p)
    femm.mi_addarc(*m_out_l, *m_out_r, 2 * a_m, 1)
    femm.mi_addarc(*m_in_l, *m_in_r, 2 * a_m, 1)
    femm.mi_addsegment(*m_in_l, *m_out_l)
    femm.mi_addsegment(*m_in_r, *m_out_r)
    femm.mi_addarc(*m_in_r, *nxt_in_l, pole_pitch - 2 * a_m, 1)

cember(R_sh, 2)
etiket((R_sh + R_ri) / 2, 0, "M-19 Steel")   # rotor back iron

for k in range(P):
    th = k * pole_pitch
    x, y = kutupsal(R_ri + h_m / 2, th)
    etiket(x, y, "NdFeB 40 MGOe", magdir=(th if k % 2 == 0 else th + 180))

etiket(R_r + g / 2, 0, "Air", 0, 0.25)       # air gap, ince mesh

femm.mi_selectcircle(0, 0, R_r + 0.2, 4)
femm.mi_setgroup(1)
femm.mi_clearselected()

# ================= NO-LOAD: B ÖLÇÜMÜ =================
femm.mi_zoomnatural()
femm.mi_saveas("pmsm_slotless.fem")
femm.mi_analyze()
femm.mi_loadsolution()
femm.mo_showdensityplot(1, 0, 2.0, 0.0, "bmag")


def br_profili(r):
    sonuc = []
    for a in range(360):
        x, y = kutupsal(r, a)
        v = femm.mo_getpointvalues(x, y)
        ar = math.radians(a)
        sonuc.append(v[1] * math.cos(ar) + v[2] * math.sin(ar))
    return sonuc


Br_gap = br_profili(R_r + g / 2)        # air gap ortası
Br_win = br_profili((R_si + R_yi) / 2)  # sargının ortası
print("Air gap Br tepe:   %.3f T" % max(abs(b) for b in Br_gap))
print("Sargi ortasi Br tepe: %.3f T" % max(abs(b) for b in Br_win))
femm.mo_close()

import matplotlib.pyplot as plt
plt.plot(range(360), Br_gap, label="Air gap (r = 29.5 mm)")
plt.plot(range(360), Br_win, label="Sargi ortasi (r = 31.5 mm)")
plt.xlabel("Aci (derece)")
plt.ylabel("Radyal B (T)")
plt.title("Slotless, no-load air-gap flux density")
plt.legend()
plt.grid(True)
plt.savefig("results/slotless_noload_B.png", dpi=150)
plt.show()

# ================= COGGING TORKU =================
adim, n_adim = 0.5, 13
aci_l, tork_l = [], []
for i in range(n_adim):
    femm.mi_analyze(1)
    femm.mi_loadsolution()
    femm.mo_groupselectblock(1)
    T = femm.mo_blockintegral(22)
    femm.mo_clearblock()
    femm.mo_close()
    aci_l.append(i * adim)
    tork_l.append(T)
    print("aci=%.1f  tork=%.5f N.m" % (i * adim, T))
    femm.mi_selectgroup(1)
    femm.mi_moverotate(0, 0, adim)
    femm.mi_clearselected()

print("Cogging tepeden tepeye: %.5f N.m" % (max(tork_l) - min(tork_l)))

plt.plot(aci_l, tork_l, "o-")
plt.xlabel("Rotor acisi (derece)")
plt.ylabel("Cogging torku (N.m)")
plt.title("Slotless cogging torque")
plt.grid(True)
plt.savefig("results/slotless_cogging.png", dpi=150)
plt.show()

input("Bitince Enter'a bas...")
femm.closefemm()