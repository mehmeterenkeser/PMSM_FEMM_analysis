import math
import femm
import os
os.makedirs("results", exist_ok=True)
# ================= STATOR PARAMETRELERİ (mm) =================
Q     = 12      # oluk sayısı
R_so  = 50.0    # stator dış yarıçapı
R_si  = 30.0    # stator iç yarıçapı
R_sb  = 42.0    # oluk tabanı yarıçapı
w_t   = 7.0     # diş genişliği
L_stk = 50.0    # paket boyu

slot_pitch = 360.0 / Q
half_w = w_t / 2
d_in  = math.degrees(math.asin(half_w / R_si))
d_out = math.degrees(math.asin(half_w / R_sb))


def kutupsal(r, aci_derece):
    a = math.radians(aci_derece)
    return (r * math.cos(a), r * math.sin(a))


# ================= FEMM'İ BAŞLAT =================
femm.openfemm()
femm.newdocument(0)
femm.mi_probdef(0, "millimeters", "planar", 1e-8, L_stk, 30)

femm.mi_getmaterial("Air")
femm.mi_getmaterial("Copper")
femm.mi_getmaterial("M-19 Steel")
femm.mi_getmaterial("NdFeB 40 MGOe")

# ================= DIŞ SINIR =================
femm.mi_addnode(R_so, 0)
femm.mi_addnode(-R_so, 0)
femm.mi_addarc(R_so, 0, -R_so, 0, 180, 2)
femm.mi_addarc(-R_so, 0, R_so, 0, 180, 2)
femm.mi_addboundprop("A0", 0, 0, 0, 0, 0, 0, 0, 0, 0)
for (x, y) in [(0, R_so), (0, -R_so)]:
    femm.mi_selectarcsegment(x, y)
    femm.mi_setarcsegmentprop(2, "A0", 0, 0)
    femm.mi_clearselected()

# ================= DİŞLER VE OLUKLAR =================
for k in range(Q):
    fi  = k * slot_pitch
    fi2 = ((k + 1) % Q) * slot_pitch

    ic_a = kutupsal(R_si, fi - d_in)
    ic_b = kutupsal(R_si, fi + d_in)
    dp_a = kutupsal(R_sb, fi - d_out)
    dp_b = kutupsal(R_sb, fi + d_out)
    ic_c = kutupsal(R_si, fi2 - d_in)
    dp_c = kutupsal(R_sb, fi2 - d_out)

    for p in (ic_a, ic_b, dp_a, dp_b, ic_c, dp_c):
        femm.mi_addnode(*p)

    femm.mi_addarc(*ic_a, *ic_b, 2 * d_in, 2)
    femm.mi_addsegment(*ic_a, *dp_a)
    femm.mi_addsegment(*ic_b, *dp_b)
    femm.mi_addarc(*dp_b, *dp_c, slot_pitch - 2 * d_out, 2)
    femm.mi_addarc(*ic_b, *ic_c, slot_pitch - 2 * d_in, 2)

# Stator demiri
r_yoke = (R_sb + R_so) / 2
femm.mi_addblocklabel(r_yoke, 0)
femm.mi_selectlabel(r_yoke, 0)
femm.mi_setblockprop("M-19 Steel", 1, 0, "<None>", 0, 0, 0)
femm.mi_clearselected()

# Oluklar (şimdilik akımsız bakır)
r_slot = (R_si + R_sb) / 2
for k in range(Q):
    x, y = kutupsal(r_slot, k * slot_pitch + slot_pitch / 2)
    femm.mi_addblocklabel(x, y)
    femm.mi_selectlabel(x, y)
    femm.mi_setblockprop("Copper", 1, 0, "<None>", 0, 0, 0)
    femm.mi_clearselected()

# Mil deliği (hava)
femm.mi_addblocklabel(0, 0)
femm.mi_selectlabel(0, 0)
femm.mi_setblockprop("Air", 1, 0, "<None>", 0, 0, 0)
femm.mi_clearselected()

# ================= ROTOR =================
P       = 10      # kutup sayısı
g       = 1.0     # hava aralığı
h_m     = 3.0     # mıknatıs kalınlığı
R_sh    = 10.0    # mil yarıçapı
alpha_m = 0.8     # mıknatıs kaplama oranı

R_r  = R_si - g
R_ri = R_r - h_m
pole_pitch = 360.0 / P
a_m = alpha_m * pole_pitch / 2

for k in range(P):
    th      = k * pole_pitch
    th_next = (k + 1) * pole_pitch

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

# Mil deliği çemberi
femm.mi_addnode(R_sh, 0)
femm.mi_addnode(-R_sh, 0)
femm.mi_addarc(R_sh, 0, -R_sh, 0, 180, 2)
femm.mi_addarc(-R_sh, 0, R_sh, 0, 180, 2)

# Rotor demiri
femm.mi_addblocklabel((R_sh + R_ri) / 2, 0)
femm.mi_selectlabel((R_sh + R_ri) / 2, 0)
femm.mi_setblockprop("M-19 Steel", 1, 0, "<None>", 0, 0, 0)
femm.mi_clearselected()

# Mıknatıslar (N-S-N-S...)
for k in range(P):
    th = k * pole_pitch
    x, y = kutupsal(R_ri + h_m / 2, th)
    magdir = th if k % 2 == 0 else th + 180
    femm.mi_addblocklabel(x, y)
    femm.mi_selectlabel(x, y)
    femm.mi_setblockprop("NdFeB 40 MGOe", 1, 0, "<None>", magdir, 0, 0)
    femm.mi_clearselected()

# Hava aralığı (ince mesh: 0.25 mm)
femm.mi_addblocklabel(R_r + g / 2, 0)
femm.mi_selectlabel(R_r + g / 2, 0)
femm.mi_setblockprop("Air", 0, 0.25, "<None>", 0, 0, 0)
femm.mi_clearselected()

# Rotoru 1 numaralı gruba al
femm.mi_selectcircle(0, 0, R_r + 0.2, 4)
femm.mi_setgroup(1)
femm.mi_clearselected()

# ================= BOŞTA ÇALIŞMA ANALİZİ =================
femm.mi_zoomnatural()
femm.mi_saveas("pmsm_noload.fem")
femm.mi_analyze()
femm.mi_loadsolution()
femm.mo_showdensityplot(1, 0, 2.0, 0.0, "bmag")

r_dis = (R_si + R_sb) / 2
B_dis = 0.0
for k in range(Q):
    x, y = kutupsal(r_dis, k * slot_pitch)
    v = femm.mo_getpointvalues(x, y)
    B_dis = max(B_dis, math.hypot(v[1], v[2]))
print("Dis ortasinda en buyuk |B|: %.3f T" % B_dis)
Br_gap = []
for a in range(360):
    x, y = kutupsal(R_r + g / 2, a)
    v = femm.mo_getpointvalues(x, y)
    ar = math.radians(a)
    Br_gap.append(v[1] * math.cos(ar) + v[2] * math.sin(ar))
print("Air gap Br tepe: %.3f T" % max(abs(b) for b in Br_gap))
femm.mo_close()

import matplotlib.pyplot as plt
plt.plot(range(360), Br_gap)
plt.xlabel("Aci (derece)")
plt.ylabel("Radyal B (T)")
plt.title("Slotted, no-load air-gap flux density")
plt.grid(True)
plt.savefig("results/slotted_noload_B.png", dpi=150)
plt.show()


# ================= COGGING TORKU =================
adim = 0.5      # derece
n_adim = 13     # 0 ... 6 derece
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
    print("aci=%.1f  tork=%.4f N.m" % (i * adim, T))
    femm.mi_selectgroup(1)
    femm.mi_moverotate(0, 0, adim)
    femm.mi_clearselected()

print("Cogging tepeden tepeye: %.4f N.m" % (max(tork_l) - min(tork_l)))

import matplotlib.pyplot as plt
plt.plot(aci_l, tork_l, "o-")
plt.xlabel("Rotor acisi (derece)")
plt.ylabel("Cogging torku (N.m)")
plt.title("Cogging torku, 12 oluk / 10 kutup")
plt.grid(True)
plt.savefig("results/slotted_cogging.png", dpi=150)
plt.show()

input("Bitince Enter'a bas...")
femm.closefemm()
