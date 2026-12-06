"""Modelo de datos independiente para el módulo 19: Trazabilidad QR & Validación Criptográfica."""
class Module19Model:
    number = 19
    def load(self, con, query=""):
        n = self.number
        sql = (f"SELECT b.*, e.nombre AS estatus, e.color AS estatus_color FROM tbl_12_m{n}_base b JOIN estatus e ON e.id=b.estatus_id")
        params = []
        if query:
            sql += " WHERE b.codigo LIKE ? OR b.descripcion LIKE ?"
            params = [f"%{query}%"] * 2
        registros = con.execute(sql + " ORDER BY b.id DESC", params).fetchall()
        configs = con.execute(f"SELECT * FROM tbl_12_m{n}_config ORDER BY id").fetchall()
        rels = con.execute(f"""SELECT r.*, b.codigo, b.descripcion, u.nombre, u.avatar FROM rel_12_m{n}_entidad r JOIN tbl_12_m{n}_base b ON b.id=r.m{n}_id JOIN usuarios u ON u.id=r.usuario_id ORDER BY r.id DESC""").fetchall()
        estatus = con.execute("SELECT * FROM estatus ORDER BY id").fetchall()
        usuarios = con.execute("SELECT id,nombre FROM usuarios ORDER BY nombre").fetchall()
        return dict(registros=registros, configs=configs, rels=rels, estatus=estatus, usuarios=usuarios)
