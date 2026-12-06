"""RAG sobre los Reglamentos de Estudios Profesionales del ITAM.

INDEXACIÓN (una vez:  python -m asesor_itam.rag)
   PDF ──► texto por página ──► un fragmento por ARTÍCULO ──► embeddings ──► ChromaDB
CONSULTA
   pregunta ──► embedding ──► los k artículos más cercanos (coseno)

Se corta por artículo y no por tamaño fijo: así cada fragmento se puede citar con exactitud
("Reglamento de Estudiantes, Art. 56°, p. 23") y la evaluación puede verificar la cita.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PDF = RAIZ / "datos" / "Reglamento_Estudiantes_Licenciatura.pdf"
CHROMA_DIR = RAIZ / "datos" / "chroma_db"
COLECCION = "reglamentos_itam"
MAX_PALABRAS = 170  # un artículo más largo se parte en varias piezas con el mismo encabezado

# clave -> (título, primera página impresa, última página impresa), según el índice del PDF
REGLAMENTOS = {
    "estudiantes": ("Reglamento de Estudiantes de Licenciatura", 5, 32),
    "pagos": ("Reglamento de Pagos de Licenciatura", 33, 42),
    "ayuda_financiera": ("Reglamento de Ayuda Financiera", 43, 52),
    "titulacion": ("Reglamento de Titulación", 53, 62),
    "servicio_social": ("Reglamento de Servicio Social", 63, 69),
}

_ARTICULO = re.compile(r"^\s*Art[ií]culo\s+(\d+)\s*[°º]?\s*\.?", re.MULTILINE)
_coleccion = None
_st = None


def _limpiar(texto: str) -> str:
    """Quita encabezados y números de página y une las palabras cortadas con guion."""
    lineas = []
    for linea in texto.splitlines():
        t = linea.strip()
        if not t or t.isdigit() or t.upper().startswith("REGLAMENTO DE") and t.isupper():
            continue
        lineas.append(t)
    texto = "\n".join(lineas)
    return re.sub(r"(\w)-\n(\w)", r"\1\2", texto)


def _partir(texto: str) -> list[str]:
    palabras = texto.split()
    if len(palabras) <= MAX_PALABRAS:
        return [texto]
    piezas, actual = [], []
    for oracion in re.split(r"(?<=[.;:])\s+", texto):
        if actual and len(" ".join(actual + [oracion]).split()) > MAX_PALABRAS:
            piezas.append(" ".join(actual))
            actual = []
        actual.append(oracion)
    if actual:
        piezas.append(" ".join(actual))
    return piezas


def fragmentos() -> list[dict]:
    """Lee el PDF y regresa un fragmento por artículo (o por parte de artículo si es largo)."""
    from pypdf import PdfReader

    paginas = PdfReader(PDF).pages
    salida = []
    for clave, (titulo, ini, fin) in REGLAMENTOS.items():
        # texto corrido del reglamento, recordando en qué página empieza cada carácter
        texto, cortes = "", []
        for num in range(ini, fin + 1):
            cortes.append((len(texto), num))
            texto += _limpiar(paginas[num - 1].extract_text() or "") + "\n"

        def pagina_de(pos: int) -> int:
            return max(n for inicio, n in cortes if inicio <= pos)

        marcas = list(_ARTICULO.finditer(texto))
        # los transitorios reinician la numeración: se conserva solo la primera aparición de cada número
        vistos, validas = set(), []
        for m in marcas:
            n = int(m.group(1))
            if n not in vistos:
                vistos.add(n)
                validas.append(m)
        for i, m in enumerate(validas):
            fin_txt = validas[i + 1].start() if i + 1 < len(validas) else len(texto)
            cuerpo = " ".join(texto[m.start():fin_txt].split())
            cuerpo = re.split(r"\s(?:CAPÍTULO|TRANSITORIOS?)\s", cuerpo)[0]  # sin el título del capítulo siguiente
            n, pag = int(m.group(1)), pagina_de(m.start())
            for j, pieza in enumerate(_partir(cuerpo)):
                salida.append({
                    "id": f"{clave}-art{n:03d}-{j:02d}",
                    "text": f"{titulo}, Artículo {n}° (página {pag})\n{pieza}",
                    "metadata": {"reglamento": clave, "titulo": titulo, "articulo": n, "pagina": pag, "parte": j},
                })
    return salida


def _modelo():
    """multilingual-e5-small: pequeño, corre en CPU y entiende español."""
    global _st
    if _st is None:
        from sentence_transformers import SentenceTransformer
        _st = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")
    return _st


def _embeddings(textos: list[str], prefijo: str) -> list[list[float]]:
    """Los modelos e5 se entrenaron con los prefijos "query: " y "passage: "; sin ellos recuperan peor."""
    return _modelo().encode([prefijo + t for t in textos], normalize_embeddings=True).tolist()


def coleccion():
    global _coleccion
    if _coleccion is None:
        import chromadb

        cliente = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _coleccion = cliente.get_or_create_collection(COLECCION, configuration={"hnsw": {"space": "cosine"}})
    return _coleccion


def indexar() -> int:
    col = coleccion()
    existentes = col.get()["ids"]
    if existentes:
        col.delete(ids=existentes)
    fr = fragmentos()
    textos = [f["text"] for f in fr]
    col.add(ids=[f["id"] for f in fr], documents=textos, metadatas=[f["metadata"] for f in fr],
            embeddings=_embeddings(textos, "passage: "))
    return len(fr)


def _fila(doc: str, meta: dict, dist: float | None = None) -> dict:
    fila = {
        "cita": f"{meta['titulo']}, Art. {meta['articulo']}°, p. {meta['pagina']}",
        "reglamento": meta["reglamento"], "articulo": meta["articulo"], "pagina": meta["pagina"],
        "texto": doc.split("\n", 1)[1],
    }
    if dist is not None:
        fila["distancia"] = round(dist, 3)
    return fila


def buscar(pregunta: str, k: int = 5, reglamento: str | None = None) -> list[dict]:
    """Los k fragmentos más parecidos a la pregunta; reglamento filtra por clave de REGLAMENTOS."""
    where = {"reglamento": reglamento} if reglamento else None
    res = coleccion().query(query_embeddings=_embeddings([pregunta], "query: "), n_results=k, where=where)
    return [_fila(d, m, x) for d, m, x in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])]


def articulo(reglamento: str, numero: int) -> list[dict]:
    """Texto completo de un artículo, por búsqueda exacta (sin embeddings)."""
    res = coleccion().get(where={"$and": [{"reglamento": reglamento}, {"articulo": numero}]})
    filas = sorted(zip(res["metadatas"], res["documents"]), key=lambda t: t[0]["parte"])
    return [_fila(d, m) for m, d in filas]


if __name__ == "__main__":
    print(f"Indexados {indexar()} fragmentos en {CHROMA_DIR}")
