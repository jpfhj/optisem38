import customtkinter as ctk
import numpy as np

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG      = "#0B1220"
CARD    = "#111827"
SIDEBAR = "#0F172A"
HOVER   = "#1E293B"
GREEN   = "#22C55E"
GREEN2  = "#16A34A"
TEXT    = "#FFFFFF"
MUTED   = "#94A3B8"
BORDER  = "#1F2937"
YELLOW  = "#F59E0B"
RED     = "#EF4444"

INTERSECCIONES   = ["Circunvalar", "Calle 80", "Calle 82", "Calle 84"]
DEMANDAS_DEFAULT = [50, 60, 55, 58]
TASAS_DEFAULT    = [0.80, 0.90, 0.85, 0.87]
LIMITE           = 90

ICONS = {
    "Dashboard":      "⬛",
    "Intersecciones": "🔀",
    "Modelo (Ax=b)":  "🧮",
    "Resultados":     "📊",
    "Escenarios":     "🔁",
    "Análisis":       "📈",
    "Reportes":       "📋",
    "Configuración":  "⚙️",
}


def resolver(b, diag):
    A = np.array([
        [diag[0], 0.10,    0.00,    0.00],
        [0.15,    diag[1], 0.10,    0.00],
        [0.00,    0.15,    diag[2], 0.10],
        [0.00,    0.00,    0.15,    diag[3]],
    ], dtype=float)
    d = np.linalg.det(A)
    if abs(d) < 1e-10:
        return None, None, None, d
    x  = np.linalg.solve(A, b)
    Ax = A @ x
    errores = [(Ax[i] - b[i]) / b[i] * 100 for i in range(4)]
    return x, Ax, errores, d


def card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=CARD,
                        corner_radius=12,
                        border_width=1,
                        border_color=BORDER, **kw)


def lbl(parent, text, size=11, bold=False, color=None, **kw):
    return ctk.CTkLabel(
        parent, text=text,
        font=ctk.CTkFont("Segoe UI", size, "bold" if bold else "normal"),
        text_color=color or TEXT, **kw)


def icon_circle(parent, symbol, color):
    frame = ctk.CTkFrame(parent, fg_color=CARD,
                         width=56, height=56,
                         corner_radius=28,
                         border_width=2,
                         border_color=color)
    frame.pack_propagate(False)
    ctk.CTkLabel(frame, text=symbol,
                 font=ctk.CTkFont("Segoe UI", 22, "bold"),
                 text_color=color,
                 fg_color=CARD).pack(expand=True)
    return frame


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OptiSem 38 — Sistema de Optimización Semafórica")
        self.geometry("1300x800")
        self.minsize(1100, 700)
        self.configure(fg_color=BG)
        self.b_vars    = []
        self.diag_vars = []
        self._build()
        self.after(400, self.calcular)

    def _build(self):
        self._build_sidebar()
        self._build_right_panel()
        self._build_main()

    # ══ SIDEBAR ══════════════════════════════════════════════
    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, width=220, fg_color=SIDEBAR,
                          corner_radius=0)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        logo = ctk.CTkFrame(sb, fg_color=SIDEBAR)
        logo.pack(fill="x", padx=20, pady=(24, 0))

        sem = ctk.CTkFrame(logo, fg_color="#0a0f0a",
                           width=40, corner_radius=10)
        sem.pack(side="left")
        sem.pack_propagate(False)
        for col in ["#dc2626", "#f59e0b", "#22c55e"]:
            ctk.CTkFrame(sem, width=22, height=22,
                         fg_color=col,
                         corner_radius=11).pack(pady=3, padx=9)

        txt = ctk.CTkFrame(logo, fg_color=SIDEBAR)
        txt.pack(side="left", padx=(12, 0))
        row = ctk.CTkFrame(txt, fg_color=SIDEBAR)
        row.pack(anchor="w")
        lbl(row, "OptiSem ", size=18, bold=True).pack(side="left")
        lbl(row, "38", size=18, bold=True, color=GREEN).pack(side="left")
        lbl(txt, "Control Semafórico Inteligente",
            size=9, color=MUTED).pack(anchor="w")

        ctk.CTkFrame(sb, height=1, fg_color=BORDER).pack(
            fill="x", padx=20, pady=20)

        lbl(sb, "  NAVEGACIÓN", size=9, color=MUTED).pack(
            anchor="w", padx=20, pady=(0, 8))

        self.menu_btns = {}
        for name in ICONS:
            btn = ctk.CTkButton(
                sb,
                text=f"  {ICONS[name]}  {name}",
                font=ctk.CTkFont("Segoe UI", 12),
                text_color=TEXT if name == "Dashboard" else MUTED,
                fg_color=HOVER if name == "Dashboard" else SIDEBAR,
                hover_color=HOVER,
                anchor="w",
                corner_radius=8,
                height=38,
                border_spacing=8,
                command=lambda n=name: self._menu_click(n)
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.menu_btns[name] = btn

        ctk.CTkFrame(sb, height=1, fg_color=BORDER).pack(
            fill="x", padx=20, pady=20)

        info = ctk.CTkFrame(sb, fg_color=HOVER, corner_radius=10)
        info.pack(fill="x", padx=12, pady=(0, 20))
        lbl(info, "📍 Corredor Cra 38",
            size=10, bold=True).pack(anchor="w", padx=12, pady=(10, 2))
        lbl(info, "Barranquilla, Atlántico",
            size=9, color=MUTED).pack(anchor="w", padx=12)
        lbl(info, "4 intersecciones activas",
            size=9, color=GREEN).pack(anchor="w", padx=12, pady=(2, 10))

    def _menu_click(self, name):
        for n, btn in self.menu_btns.items():
            btn.configure(
                fg_color=HOVER if n == name else SIDEBAR,
                text_color=TEXT if n == name else MUTED)
        self.calcular()

    # ══ PANEL DERECHO ════════════════════════════════════════
    def _build_right_panel(self):
        rp = ctk.CTkFrame(self, width=240, fg_color=SIDEBAR,
                          corner_radius=0)
        rp.pack(side="right", fill="y")
        rp.pack_propagate(False)

        lbl(rp, "RESUMEN DEL SISTEMA", size=9,
            color=MUTED).pack(anchor="w", padx=16, pady=(20, 12))

        estado_card = card(rp)
        estado_card.pack(fill="x", padx=12, pady=(0, 12))

        self._res_icon_frame = ctk.CTkFrame(estado_card, fg_color=CARD)
        self._res_icon_frame.pack(pady=(16, 8))
        icon_circle(self._res_icon_frame, "·", MUTED).pack()

        self.res_titulo = lbl(estado_card, "—", size=14,
                              bold=True, color=GREEN)
        self.res_titulo.pack()
        self.res_desc = lbl(estado_card, "", size=9,
                            color=MUTED, wraplength=190)
        self.res_desc.pack(padx=12, pady=(4, 16))

        ctk.CTkFrame(rp, height=1, fg_color=BORDER).pack(
            fill="x", padx=12, pady=(0, 12))

        for lbl_txt, attr in [
            ("det(A)", "r_det"),
            ("Condición", "r_cond"),
            ("Estado", "r_estado"),
        ]:
            r = ctk.CTkFrame(rp, fg_color=SIDEBAR)
            r.pack(fill="x", padx=16, pady=4)
            lbl(r, lbl_txt, size=9, color=MUTED).pack(anchor="w")
            l = lbl(r, "—", size=12, bold=True, color=GREEN)
            l.pack(anchor="w")
            setattr(self, attr, l)

        ctk.CTkFrame(rp, height=1, fg_color=BORDER).pack(
            fill="x", padx=12, pady=12)

        lbl(rp, "EVALUACIÓN", size=9, color=MUTED).pack(
            anchor="w", padx=16, pady=(0, 8))

        self._rp_eval_frame = ctk.CTkFrame(rp, fg_color=SIDEBAR)
        self._rp_eval_frame.pack(pady=(4, 8))
        icon_circle(self._rp_eval_frame, "·", MUTED).pack()

        self.rp_eval_titulo = lbl(rp, "—", size=13,
                                  bold=True, color=GREEN)
        self.rp_eval_titulo.pack()
        self.rp_eval_desc = lbl(rp, "", size=9, color=MUTED,
                                wraplength=200)
        self.rp_eval_desc.pack(padx=12, pady=(4, 0))

        ctk.CTkFrame(rp, height=1, fg_color=BORDER).pack(
            fill="x", padx=12, pady=12)

        lbl(rp, "ACCIONES RÁPIDAS", size=9,
            color=MUTED).pack(anchor="w", padx=16, pady=(0, 8))

        for txt in ["＋  Nuevo escenario",
                    "⇄  Comparar escenarios",
                    "↓  Exportar resultados",
                    "⎙  Generar reporte"]:
            ctk.CTkButton(rp, text=txt,
                          font=ctk.CTkFont("Segoe UI", 10),
                          fg_color=HOVER, text_color=MUTED,
                          hover_color=BORDER, height=30,
                          anchor="w",
                          corner_radius=6).pack(
                              fill="x", padx=12, pady=2)

    def _update_icon(self, container, symbol, color):
        for w in container.winfo_children():
            w.destroy()
        icon_circle(container, symbol, color).pack()

    # ══ MAIN ═════════════════════════════════════════════════
    def _build_main(self):
        main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        main.pack(side="left", fill="both", expand=True)

        top = ctk.CTkFrame(main, fg_color=SIDEBAR,
                           height=64, corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)

        left_top = ctk.CTkFrame(top, fg_color=SIDEBAR)
        left_top.pack(side="left", padx=24, pady=10)
        lbl(left_top,
            "Optimización Semafórica — Carrera 38, Barranquilla",
            size=14, bold=True).pack(anchor="w")
        lbl(left_top,
            "Modelo matemático: Ax = b  ·  4 intersecciones activas",
            size=10, color=MUTED).pack(anchor="w")

        right_top = ctk.CTkFrame(top, fg_color=SIDEBAR)
        right_top.pack(side="right", padx=24)

        pill = ctk.CTkFrame(right_top, fg_color="#052e16",
                            corner_radius=20)
        pill.pack(side="right", padx=(8, 0))
        ctk.CTkFrame(pill, width=8, height=8,
                     fg_color=GREEN,
                     corner_radius=4).pack(
                         side="left", padx=(8, 4), pady=10)
        lbl(pill, "Sistema activo", size=10,
            color=GREEN).pack(side="left", padx=(0, 10))

        ctk.CTkButton(right_top, text="  ▶  Calcular",
                      font=ctk.CTkFont("Segoe UI", 12, "bold"),
                      fg_color=GREEN, text_color="#000",
                      hover_color=GREEN2,
                      width=140, height=40,
                      corner_radius=8,
                      command=self.calcular).pack(side="right")

        scroll = ctk.CTkScrollableFrame(main, fg_color=BG)
        scroll.pack(fill="both", expand=True, padx=20, pady=16)

        self._build_corredor(scroll)
        self._build_mid_row(scroll)
        self._build_tiempos(scroll)
        self._build_verificacion(scroll)

    # ── CORREDOR — diseño M2 vertical con anillo exterior ────
    def _build_corredor(self, parent):
        lbl(parent, "Corredor Carrera 38",
            size=13, bold=True).pack(anchor="w", pady=(0, 8))

        c = card(parent)
        c.pack(fill="x", pady=(0, 16))

        inner = ctk.CTkFrame(c, fg_color=CARD)
        inner.pack(pady=28, padx=40)

        self.sem_lights = []
        self.sem_rings  = []

        for i, nombre in enumerate(INTERSECCIONES):
            col = ctk.CTkFrame(inner, fg_color=CARD)
            col.pack(side="left", padx=20)

            # Carcasa VERTICAL — M2 anillo exterior
            carcasa = ctk.CTkFrame(col, fg_color="#0a0f0a",
                                   width=58, corner_radius=14,
                                   border_width=1,
                                   border_color="#1e3a5f")
            carcasa.pack()
            carcasa.pack_propagate(False)

            lights = []
            rings  = []

            for base_ring, base_light, active in [
                ("#2a0808", "#FF2D2D", False),
                ("#2a1f00", "#F59E0B", False),
                ("#052e16", "#22C55E", True),
            ]:
                # Anillo exterior
                ring = ctk.CTkFrame(carcasa,
                                    width=40, height=40,
                                    corner_radius=20,
                                    fg_color=base_ring)
                ring.pack(pady=6, padx=9)
                ring.pack_propagate(False)

                # Luz interior
                light = ctk.CTkFrame(ring,
                                     width=28, height=28,
                                     corner_radius=14,
                                     fg_color=base_light if active else base_ring)
                light.place(relx=0.5, rely=0.5, anchor="center")

                lights.append(light)
                rings.append(ring)

            self.sem_lights.append(lights)
            self.sem_rings.append(rings)

            lbl(col, nombre, size=10, bold=True,
                color=TEXT).pack(pady=(10, 0))
            lbl(col, f"Int. {i+1}", size=8,
                color=MUTED).pack()

            if i < 3:
                sep = ctk.CTkFrame(inner, fg_color=CARD)
                sep.pack(side="left", padx=8)
                ctk.CTkFrame(sep, height=2, width=60,
                             fg_color=GREEN,
                             corner_radius=1).pack(pady=30)

    # ── FILA MEDIA ────────────────────────────────────────────
    def _build_mid_row(self, parent):
        row = ctk.CTkFrame(parent, fg_color=BG)
        row.pack(fill="x", pady=(0, 16))

        dem = card(row)
        dem.pack(side="left", fill="both", expand=True, padx=(0, 8))

        lbl(dem, "Demanda vehicular (b)",
            size=11, bold=True).pack(anchor="w", padx=16, pady=(16, 4))
        lbl(dem, "veh/min  ·  tasa de paso diagonal",
            size=9, color=MUTED).pack(anchor="w", padx=16, pady=(0, 12))

        hdr = ctk.CTkFrame(dem, fg_color=HOVER, corner_radius=6)
        hdr.pack(fill="x", padx=12, pady=(0, 6))
        for txt, w in [("Intersección", 120), ("veh/min", 80), ("tasa", 70)]:
            lbl(hdr, txt, size=9, color=MUTED,
                width=w).pack(side="left", padx=8, pady=6)

        for i, nombre in enumerate(INTERSECCIONES):
            r = ctk.CTkFrame(dem, fg_color=CARD)
            r.pack(fill="x", padx=12, pady=3)

            lbl(r, nombre, size=10, width=120,
                color=TEXT).pack(side="left", padx=8)

            bv = ctk.StringVar(value=str(DEMANDAS_DEFAULT[i]))
            e1 = ctk.CTkEntry(r, textvariable=bv, width=75,
                              font=ctk.CTkFont("Segoe UI", 11),
                              fg_color=HOVER,
                              border_color=BORDER,
                              border_width=1,
                              corner_radius=6)
            e1.pack(side="left", padx=4, pady=4)
            e1.bind("<FocusIn>",
                    lambda e, w=e1: w.configure(border_color=GREEN))
            e1.bind("<FocusOut>",
                    lambda e, w=e1: w.configure(border_color=BORDER))
            self.b_vars.append(bv)

            dv = ctk.StringVar(value=str(TASAS_DEFAULT[i]))
            e2 = ctk.CTkEntry(r, textvariable=dv, width=60,
                              font=ctk.CTkFont("Segoe UI", 10),
                              fg_color=HOVER,
                              border_color=BORDER,
                              border_width=1,
                              corner_radius=6)
            e2.pack(side="left", padx=4)
            e2.bind("<FocusIn>",
                    lambda e, w=e2: w.configure(border_color=GREEN))
            e2.bind("<FocusOut>",
                    lambda e, w=e2: w.configure(border_color=BORDER))
            self.diag_vars.append(dv)

        ctk.CTkFrame(dem, height=12, fg_color=CARD).pack()

        mat = card(row)
        mat.pack(side="left", fill="both", expand=True, padx=(0, 8))

        lbl(mat, "Matriz A — Tasas de paso",
            size=11, bold=True).pack(anchor="w", padx=16, pady=(16, 12))

        A_vals = [
            [1.00, -0.25, -0.15, -0.10],
            [-0.25, 1.00, -0.25, -0.15],
            [-0.15, -0.25, 1.00, -0.25],
            [-0.10, -0.15, -0.25, 1.00],
        ]

        mat_frame = ctk.CTkFrame(mat, fg_color=CARD)
        mat_frame.pack(padx=16, pady=(0, 16))

        hrow = ctk.CTkFrame(mat_frame, fg_color=CARD)
        hrow.pack()
        lbl(hrow, "", size=9, width=32).pack(side="left")
        for j in range(1, 5):
            lbl(hrow, str(j), size=9, color=MUTED,
                width=60).pack(side="left")

        for i, fila in enumerate(A_vals):
            mrow = ctk.CTkFrame(mat_frame, fg_color=CARD)
            mrow.pack(pady=2)
            lbl(mrow, str(i+1), size=9, color=MUTED,
                width=32).pack(side="left")
            for j, val in enumerate(fila):
                is_diag = i == j
                ctk.CTkLabel(
                    mrow,
                    text=f"{val:.2f}",
                    width=60,
                    font=ctk.CTkFont("Segoe UI", 10,
                                     "bold" if is_diag else "normal"),
                    text_color=GREEN if is_diag else (TEXT if val != 0 else MUTED),
                    fg_color="#052e16" if is_diag else HOVER,
                    corner_radius=6
                ).pack(side="left", padx=2, pady=2)

        inf = card(row, width=200)
        inf.pack(side="left", fill="y")
        inf.pack_propagate(False)

        lbl(inf, "Información\ndel modelo",
            size=11, bold=True).pack(anchor="w", padx=16, pady=(16, 12))

        for lbl_txt, attr, default in [
            ("Modelo",    "inf_modelo", "Ax = b"),
            ("det(A)",    "inf_det",    "—"),
            ("Condición", "inf_cond",   "—"),
            ("Estado",    "inf_estado", "—"),
        ]:
            ctk.CTkFrame(inf, height=1,
                         fg_color=BORDER).pack(fill="x", padx=12)
            lbl(inf, lbl_txt, size=9,
                color=MUTED).pack(anchor="w", padx=16, pady=(8, 2))
            l = lbl(inf, default, size=11, bold=True, color=GREEN)
            l.pack(anchor="w", padx=16, pady=(0, 6))
            setattr(self, attr, l)

    # ── TIEMPOS ÓPTIMOS ───────────────────────────────────────
    def _build_tiempos(self, parent):
        lbl(parent, "Tiempos óptimos en verde — x = A⁻¹b",
            size=13, bold=True).pack(anchor="w", pady=(0, 8))

        c = card(parent)
        c.pack(fill="x", pady=(0, 16))

        self.bar_frames  = []
        self.bar_fills   = []
        self.time_lbls   = []
        self.status_lbls = []

        for i, nombre in enumerate(INTERSECCIONES):
            row = ctk.CTkFrame(c, fg_color=CARD)
            row.pack(fill="x", padx=20, pady=8)

            lbl(row, f"Cra 38 × {nombre}",
                size=10, width=200,
                color=TEXT).pack(side="left")
            lbl(row, f"Int. {i+1}", size=9,
                color=MUTED, width=40).pack(side="left")

            bf = ctk.CTkFrame(row, fg_color=HOVER,
                              height=20, corner_radius=10)
            bf.pack(side="left", fill="x", expand=True, padx=12)

            fill = ctk.CTkFrame(bf, fg_color=GREEN,
                                height=20, corner_radius=10, width=10)
            fill.place(x=0, y=0, relheight=1)

            tl = lbl(row, "— s", size=12, bold=True,
                     color=GREEN, width=70)
            tl.pack(side="left", padx=(8, 0))

            sl = lbl(row, "", size=9, color=MUTED, width=100)
            sl.pack(side="left")

            self.bar_frames.append(bf)
            self.bar_fills.append(fill)
            self.time_lbls.append(tl)
            self.status_lbls.append(sl)

        ctk.CTkFrame(c, height=8, fg_color=CARD).pack()

    # ── VERIFICACIÓN ─────────────────────────────────────────
    def _build_verificacion(self, parent):
        row = ctk.CTkFrame(parent, fg_color=BG)
        row.pack(fill="x", pady=(0, 20))

        ver = card(row)
        ver.pack(side="left", fill="both", expand=True, padx=(0, 12))

        lbl(ver, "Verificación Ax = b",
            size=11, bold=True).pack(anchor="w", padx=16, pady=(16, 8))

        cols = [("Intersección", 150), ("Ax (calc.)", 100),
                ("b (demanda)", 100), ("Error abs.", 90),
                ("Error rel.", 90), ("Estado", 70)]

        hdr = ctk.CTkFrame(ver, fg_color=HOVER, corner_radius=8)
        hdr.pack(fill="x", padx=12, pady=(0, 6))
        for col_name, w in cols:
            lbl(hdr, col_name, size=9, color=MUTED,
                width=w).pack(side="left", padx=8, pady=8)

        self.ver_rows = []
        for i in range(4):
            r = ctk.CTkFrame(ver,
                             fg_color="#0d1520" if i % 2 == 0 else CARD,
                             corner_radius=6)
            r.pack(fill="x", padx=12, pady=2)
            cells = []
            for _, w in cols:
                l = lbl(r, "—", size=10, color=MUTED, width=w)
                l.pack(side="left", padx=8, pady=6)
                cells.append(l)
            self.ver_rows.append(cells)

        ctk.CTkFrame(ver, height=12, fg_color=CARD).pack()

        ev = card(row, width=220)
        ev.pack(side="left", fill="y")
        ev.pack_propagate(False)

        lbl(ev, "Evaluación",
            size=11, bold=True).pack(anchor="w", padx=16, pady=(16, 8))

        self._ev_icon_frame = ctk.CTkFrame(ev, fg_color=CARD)
        self._ev_icon_frame.pack(pady=(8, 6))
        icon_circle(self._ev_icon_frame, "·", MUTED).pack()

        self.ev_titulo = lbl(ev, "—", size=15, bold=True, color=GREEN)
        self.ev_titulo.pack()

        self.ev_desc = lbl(ev, "", size=9, color=MUTED, wraplength=190)
        self.ev_desc.pack(padx=16, pady=(6, 0))

        ctk.CTkButton(ev, text="Ver recomendaciones →",
                      font=ctk.CTkFont("Segoe UI", 10),
                      fg_color=HOVER, text_color=MUTED,
                      hover_color=BORDER, height=34,
                      corner_radius=8,
                      command=self._recomendaciones).pack(
                          padx=16, pady=(16, 16), fill="x")

    # ── CALCULAR ─────────────────────────────────────────────
    def calcular(self):
        try:
            b    = [float(v.get()) for v in self.b_vars]
            diag = [float(v.get()) for v in self.diag_vars]
        except ValueError:
            return

        x, Ax, errores, d = resolver(b, diag)
        inv = x is not None

        self.inf_det.configure(
            text=f"{d:.4f}", text_color=GREEN if inv else RED)
        self.inf_cond.configure(
            text="● Buena" if inv else "● Singular",
            text_color=GREEN if inv else RED)
        self.inf_estado.configure(
            text="Solución única" if inv else "Sin solución",
            text_color=GREEN if inv else RED)
        self.r_det.configure(
            text=f"{d:.4f}", text_color=GREEN if inv else RED)
        self.r_cond.configure(
            text="● Buena" if inv else "● Singular",
            text_color=GREEN if inv else RED)
        self.r_estado.configure(
            text="● Solución única" if inv else "● Sin solución",
            text_color=GREEN if inv else RED)

        if not inv:
            self._update_icon(self._res_icon_frame, "✕", RED)
            self.res_titulo.configure(text="Sin solución", text_color=RED)
            self.res_desc.configure(text="det(A) ≈ 0. Revisa los datos.")
            return

        self._update_icon(self._res_icon_frame, "✓", GREEN)
        self.res_titulo.configure(text="Solución única", text_color=GREEN)
        self.res_desc.configure(
            text="El sistema tiene solución única (det(A) ≠ 0).")

        # Semáforos M2 — anillo exterior + luz interior
        for i, xi in enumerate(x):
            lights = self.sem_lights[i]
            rings  = self.sem_rings[i]
            if xi <= LIMITE * 0.8:
                # Verde activo
                rings[0].configure(fg_color="#2a0808")
                lights[0].configure(fg_color="#2a0808")
                rings[1].configure(fg_color="#2a1f00")
                lights[1].configure(fg_color="#2a1f00")
                rings[2].configure(fg_color="#052e16")
                lights[2].configure(fg_color="#22C55E")
            elif xi <= LIMITE:
                # Amarillo activo
                rings[0].configure(fg_color="#2a0808")
                lights[0].configure(fg_color="#2a0808")
                rings[1].configure(fg_color="#2a1f00")
                lights[1].configure(fg_color="#F59E0B")
                rings[2].configure(fg_color="#052e16")
                lights[2].configure(fg_color="#052e16")
            else:
                # Rojo activo
                rings[0].configure(fg_color="#2a0808")
                lights[0].configure(fg_color="#FF2D2D")
                rings[1].configure(fg_color="#2a1f00")
                lights[1].configure(fg_color="#2a1f00")
                rings[2].configure(fg_color="#052e16")
                lights[2].configure(fg_color="#052e16")

        self.update_idletasks()
        for i, xi in enumerate(x):
            color = (GREEN if xi <= LIMITE * 0.8
                     else YELLOW if xi <= LIMITE else RED)
            pct = min(xi / (LIMITE * 1.1), 1.0)
            bf  = self.bar_frames[i]
            bf.update_idletasks()
            w = max(int(bf.winfo_width() * pct), 8)
            self.bar_fills[i].configure(width=w, fg_color=color)
            self.time_lbls[i].configure(
                text=f"{xi:.1f} s", text_color=color)
            if xi <= LIMITE * 0.8:
                stxt, scol = "✓ Viable", GREEN
            elif xi <= LIMITE:
                stxt, scol = "⚠ Precaución", YELLOW
            else:
                stxt, scol = "✕ Crítico", RED
            self.status_lbls[i].configure(text=stxt, text_color=scol)

        for i in range(4):
            err_abs = Ax[i] - b[i]
            err_rel = errores[i]
            ok = abs(err_rel) < 0.1
            self.ver_rows[i][0].configure(
                text=INTERSECCIONES[i], text_color=TEXT)
            self.ver_rows[i][1].configure(
                text=f"{Ax[i]:.2f}", text_color=TEXT)
            self.ver_rows[i][2].configure(
                text=f"{b[i]:.0f}", text_color=TEXT)
            self.ver_rows[i][3].configure(
                text=f"{err_abs:+.4f}", text_color=MUTED)
            self.ver_rows[i][4].configure(
                text=f"{err_rel:+.3f}%",
                text_color=GREEN if ok else YELLOW)
            self.ver_rows[i][5].configure(
                text="✓" if ok else "≈",
                text_color=GREEN if ok else YELLOW)

        sobre = [xi for xi in x if xi > LIMITE]
        if not sobre:
            ic, ti, de, co = ("✓", "Suficiente",
                "La semaforización es adecuada para la demanda actual.",
                GREEN)
        elif len(sobre) <= 2:
            ic, ti, de, co = ("!", "Precaución",
                f"{len(sobre)} intersección(es) cerca del límite.",
                YELLOW)
        else:
            ic, ti, de, co = ("✕", "Crítico",
                "Se requieren medidas adicionales urgentes.",
                RED)

        self._update_icon(self._ev_icon_frame, ic, co)
        self.ev_titulo.configure(text=ti, text_color=co)
        self.ev_desc.configure(text=de)

        self._update_icon(self._rp_eval_frame, ic, co)
        self.rp_eval_titulo.configure(text=ti, text_color=co)
        self.rp_eval_desc.configure(text=de)

    # ── RECOMENDACIONES ───────────────────────────────────────
    def _recomendaciones(self):
        win = ctk.CTkToplevel(self)
        win.title("Recomendaciones operativas")
        win.geometry("460x320")
        win.configure(fg_color=CARD)

        lbl(win, "Recomendaciones por intersección",
            size=13, bold=True).pack(padx=24, pady=(20, 4), anchor="w")
        lbl(win, "Basado en los tiempos óptimos calculados",
            size=9, color=MUTED).pack(padx=24, anchor="w", pady=(0, 16))

        ctk.CTkFrame(win, height=1, fg_color=BORDER).pack(
            fill="x", padx=20, pady=(0, 12))

        for i, tl in enumerate(self.time_lbls):
            try:
                val = float(tl.cget("text").replace(" s", ""))
            except Exception:
                continue
            if val > LIMITE:
                msg = f"✕  {INTERSECCIONES[i]}: {val:.1f}s — Desvío o carril adicional"
                col = RED
            elif val > LIMITE * 0.8:
                msg = f"!  {INTERSECCIONES[i]}: {val:.1f}s — Monitorear"
                col = YELLOW
            else:
                msg = f"✓  {INTERSECCIONES[i]}: {val:.1f}s — Operación normal"
                col = GREEN
            lbl(win, msg, size=10,
                color=col).pack(padx=24, anchor="w", pady=4)

        ctk.CTkButton(win, text="Cerrar",
                      fg_color=HOVER, text_color=MUTED,
                      hover_color=BORDER, corner_radius=8,
                      command=win.destroy).pack(pady=20)


if __name__ == "__main__":
    app = App()
    app.mainloop()