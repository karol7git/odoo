"""
Script de prueba para conectarse a Odoo Community por API (XML-RPC).
Esto es lo mismo que CIG haría para traer datos contables al dashboard.
"""
import xmlrpc.client

# ── Configuración de conexión ──
ODOO_URL = "http://localhost:8069"
ODOO_DB = "cig_odoo"
ODOO_USER = "admin@test.com"    # El email que pusiste al crear la BD en Odoo
ODOO_PASSWORD = "admin123#"     # El password que pusiste al crear la BD en Odoo

# ── 1. Autenticación ──
print("=" * 50)
print("1. Conectando a Odoo...")
common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")
version = common.version()
print(f"   Odoo version: {version['server_version']}")

uid = common.authenticate(ODOO_DB, ODOO_USER, ODOO_PASSWORD, {})
if uid:
    print(f"   Autenticado! User ID: {uid}")
else:
    print("   ERROR: No se pudo autenticar. Verifica email y password.")
    exit(1)

# ── 2. Conexión a modelos (para leer datos) ──
models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")

# ── 3. Leer Plan de Cuentas ──
print("\n" + "=" * 50)
print("2. Plan de Cuentas (account.account)")
print("-" * 50)
cuentas = models.execute_kw(
    ODOO_DB, uid, ODOO_PASSWORD,
    "account.account", "search_read",
    [[]],
    {"fields": ["code", "name", "account_type"], "limit": 10}
)
for c in cuentas:
    print(f"   {c['code']} - {c['name']} ({c['account_type']})")

# ── 4. Leer Facturas ──
print("\n" + "=" * 50)
print("3. Facturas (account.move)")
print("-" * 50)
facturas = models.execute_kw(
    ODOO_DB, uid, ODOO_PASSWORD,
    "account.move", "search_read",
    [[["move_type", "in", ["out_invoice", "in_invoice"]]]],
    {"fields": ["name", "partner_id", "amount_total", "state", "move_type", "invoice_date"], "limit": 10}
)
if facturas:
    for f in facturas:
        tipo = "Venta" if f["move_type"] == "out_invoice" else "Compra"
        partner = f["partner_id"][1] if f["partner_id"] else "Sin cliente"
        print(f"   {f['name']} | {tipo} | {partner} | ${f['amount_total']:,.2f} | {f['state']} | {f['invoice_date']}")
else:
    print("   No hay facturas demo. Prueba crear una desde Odoo web.")

# ── 5. Leer Diarios Contables ──
print("\n" + "=" * 50)
print("4. Diarios Contables (account.journal)")
print("-" * 50)
diarios = models.execute_kw(
    ODOO_DB, uid, ODOO_PASSWORD,
    "account.journal", "search_read",
    [[]],
    {"fields": ["name", "type", "code"], "limit": 10}
)
for d in diarios:
    print(f"   {d['code']} - {d['name']} ({d['type']})")

# ── 6. Leer Pagos ──
print("\n" + "=" * 50)
print("5. Pagos (account.payment)")
print("-" * 50)
pagos = models.execute_kw(
    ODOO_DB, uid, ODOO_PASSWORD,
    "account.payment", "search_read",
    [[]],
    {"fields": ["name", "partner_id", "amount", "state", "payment_type", "date"], "limit": 10}
)
if pagos:
    for p in pagos:
        partner = p["partner_id"][1] if p["partner_id"] else "Sin tercero"
        tipo = "Ingreso" if p["payment_type"] == "inbound" else "Egreso"
        print(f"   {p['name']} | {tipo} | {partner} | ${p['amount']:,.2f} | {p['state']} | {p['date']}")
else:
    print("   No hay pagos demo.")

print("\n" + "=" * 50)
print("API funcionando! Estos datos son los que CIG traeria para dashboards.")
print("=" * 50)
