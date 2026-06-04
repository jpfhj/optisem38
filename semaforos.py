import numpy as np

# ── DATOS DEL MODELO ──────────────────────────────────────────

# Matriz de coeficientes A (tasa de paso y relación entre intersecciones)
A = np.array([
    [0.80, 0.10, 0.00, 0.00],
    [0.15, 0.90, 0.10, 0.00],
    [0.00, 0.15, 0.85, 0.10],
    [0.00, 0.00, 0.15, 0.87]
])

# Vector de demanda b (vehículos/minuto por intersección)
b = np.array([50, 60, 55, 58], dtype=float)

intersecciones = [
    "Cra 38 × Circunvalar",
    "Cra 38 × Calle 80",
    "Cra 38 × Calle 82",
    "Cra 38 × Calle 84"
]

# ── ANÁLISIS DE LA MATRIZ ─────────────────────────────────────

det = np.linalg.det(A)
print(f"\nDeterminante de A: {det:.4f}")

if abs(det) < 1e-10:
    print("La matriz A es SINGULAR → no hay solución única.")
else:
    print("La matriz A es INVERTIBLE → existe solución única.\n")

    # ── SOLUCIÓN DEL SISTEMA ──────────────────────────────────

    x = np.linalg.solve(A, b)

    print("─" * 45)
    print(f"{'Intersección':<25} {'Tiempo óptimo (s)':>18}")
    print("─" * 45)
    for i, interseccion in enumerate(intersecciones):
        print(f"{interseccion:<25} {x[i]:>17.2f} s")
    print("─" * 45)

    # ── VERIFICACIÓN: Ax debe ser igual a b ───────────────────

    b_verificado = A @ x
    print("\nVerificación (Ax ≈ b):")
    for i in range(len(b)):
        print(f"  {intersecciones[i]}: calculado={b_verificado[i]:.2f}, esperado={b[i]:.2f}")

    # ── ESCENARIO: aumento de flujo del 20% ───────────────────

    print("\nEscenario: aumento de demanda del 20%")
    b_nuevo = b * 1.20
    x_nuevo = np.linalg.solve(A, b_nuevo)

    print("─" * 45)
    for i in range(len(intersecciones)):
        estado = "⚠ SUPERA 90s" if x_nuevo[i] > 90 else "✓ Viable"
        print(f"  {intersecciones[i]}: {x_nuevo[i]:.2f} s  {estado}")
    print("─" * 45)