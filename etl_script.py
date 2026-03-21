import gzip
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://admin:dev_password@bio_db:5432/genomic_db"

def crear_tabla():
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conexion:
        conexion.execute(text("""
            CREATE TABLE IF NOT EXISTS variantes_mt (
                id SERIAL PRIMARY KEY,
                chrom TEXT,
                pos INTEGER,
                ref TEXT,
                alt TEXT,
                qual DOUBLE PRECISION,
                filter TEXT,
                variant_type TEXT,
                UNIQUE (chrom, pos, ref, alt)
            );
        """))
        conexion.execute(text("""
            CREATE TABLE IF NOT EXISTS individuos (
                id SERIAL PRIMARY KEY,
                nombre TEXT UNIQUE
            );
        """))
        conexion.commit()
    print("🏗️ Tablas blindadas y listas.")

def cargar_datos_vcf():
    engine = create_engine(DATABASE_URL)
    ruta_vcf = "./data/ALL.chrMT.phase3_callmom-v0_4.20130502.genotypes.vcf.gz"
    
    print("🧬 Cargando variantes (Modo Idempotente)...")
    try:
        with gzip.open(ruta_vcf, 'rt') as f, engine.connect() as conexion:
            contador = 0
            for linea in f:
                if linea.startswith('#'): continue
                
                cols = linea.strip().split('\t')
                info = cols[7].split(';')
                vt = [x for x in info if x.startswith('VT=')]
                tipo = vt[0].replace('VT=', '') if vt else 'UNKNOWN'
                
                # ON CONFLICT es la clave de la idempotencia
                conexion.execute(text("""
                    INSERT INTO variantes_mt (chrom, pos, ref, alt, qual, filter, variant_type)
                    VALUES (:chrom, :pos, :ref, :alt, :qual, :filter, :variant_type)
                    ON CONFLICT (chrom, pos, ref, alt) DO NOTHING
                """), {
                    "chrom": cols[0], "pos": int(cols[1]), "ref": cols[3],
                    "alt": cols[4], "qual": float(cols[5]) if cols[5] != '.' else 0.0,
                    "filter": cols[6], "variant_type": tipo
                })
                
                contador += 1
                if contador % 1000 == 0: print(f"🚀 {contador} procesadas...")
            
            conexion.commit()
            print(f"✅ Proceso terminado. Total variantes en archivo: {contador}")
    except Exception as e:
        print(f"❌ Error: {e}")

def cargar_individuos():
    engine = create_engine(DATABASE_URL)
    ruta_vcf = "./data/ALL.chrMT.phase3_callmom-v0_4.20130502.genotypes.vcf.gz"
    
    try:
        with gzip.open(ruta_vcf, 'rt') as f, engine.connect() as conexion:
            for linea in f:
                if linea.startswith('#CHROM'):
                    nombres = linea.strip().split('\t')[9:]
                    for nombre in nombres:
                        conexion.execute(
                            text("INSERT INTO individuos (nombre) VALUES (:nombre) ON CONFLICT DO NOTHING"),
                            {"nombre": nombre}
                        )
                    conexion.commit()
                    print(f"✅ {len(nombres)} individuos verificados.")
                    break
    except Exception as e:
        print(f"❌ Error en individuos: {e}")

if __name__ == "__main__":
    crear_tabla()
    cargar_datos_vcf()
    cargar_individuos()