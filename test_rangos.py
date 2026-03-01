"""Test rápido de rangos prohibidos."""
from validators.serial_validator import validar_serial

tests = [
    # Bs50 - dentro de cada rango
    ("67500000 B", "prohibido", "Bs50 r1"),
    ("69100000 B", "prohibido", "Bs50 r2"),
    ("69700000 B", "prohibido", "Bs50 r3"),
    ("70000000 B", "prohibido", "Bs50 r4"),
    ("70500000 B", "prohibido", "Bs50 r5"),
    ("71000000 B", "prohibido", "Bs50 r6"),
    ("80000000 B", "prohibido", "Bs50 r7"),
    ("86500000 B", "prohibido", "Bs50 r8"),
    ("91000000 B", "prohibido", "Bs50 r9"),
    ("92000000 B", "prohibido", "Bs50 r10"),
    # Bs20
    ("90000000 B", "prohibido", "Bs20 r1"),
    ("96700000 B", "prohibido", "Bs20 r2"),
    ("100000000 B", "prohibido", "Bs20 r3"),
    ("100500000 B", "prohibido", "Bs20 r4"),
    ("109500000 B", "prohibido", "Bs20 r5"),
    ("110700000 B", "prohibido", "Bs20 r6"),
    ("111100000 B", "prohibido", "Bs20 r7"),
    ("112000000 B", "prohibido", "Bs20 r8"),
    ("112500000 B", "prohibido", "Bs20 r9"),
    ("113000000 B", "prohibido", "Bs20 r10"),
    ("114300000 B", "prohibido", "Bs20 r11"),
    ("114700000 B", "prohibido", "Bs20 r12"),
    ("115200000 B", "prohibido", "Bs20 r13"),
    ("118800000 B", "prohibido", "Bs20 r14"),
    ("119200000 B", "prohibido", "Bs20 r15"),
    ("120700000 B", "prohibido", "Bs20 r16"),
    # Bs10
    ("77300000 B", "prohibido", "Bs10 r1"),
    ("78200000 B", "prohibido", "Bs10 r2"),
    ("85000000 B", "prohibido", "Bs10 r3"),
    ("96500000 B", "prohibido", "Bs10 r4"),
    ("97000000 B", "prohibido", "Bs10 r5"),
    ("98300000 B", "prohibido", "Bs10 r6"),
    ("105000000 B", "prohibido", "Bs10 r7"),
    ("105500000 B", "prohibido", "Bs10 r8"),
    ("106800000 B", "prohibido", "Bs10 r9"),
    ("107700000 B", "prohibido", "Bs10 r10"),
    ("108100000 B", "prohibido", "Bs10 r11"),
    ("109500000 B", "prohibido", "Bs10 r12"),
    # Válidos (fuera de rangos)
    ("011025800 B", "valido", "Valido 1"),
    ("50000000 B", "valido", "Valido 2"),
    ("12345678 A", "no_serie_b", "Otra serie"),
    ("hola", "no_detectado", "Sin numero"),
]

ok = 0
fail = 0
for serial, esperado, desc in tests:
    r = validar_serial(serial)
    if r["status"] == esperado:
        ok += 1
        print(f"  OK  {desc:15s} {serial:15s} => {r['status']}")
    else:
        fail += 1
        print(f"FAIL  {desc:15s} {serial:15s} => {r['status']} (esperado: {esperado})")

print(f"\n{'='*50}")
print(f"Resultado: {ok}/{len(tests)} tests pasaron")
if fail:
    print(f"FALLARON: {fail}")
else:
    print("TODOS LOS TESTS PASARON")
