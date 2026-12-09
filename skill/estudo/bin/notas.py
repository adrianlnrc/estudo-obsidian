"""Leitura das notas do vault usadas pela skill /estudo: cabeçalho, seções e busca de assuntos."""
import os, re, unicodedata

CAB = re.compile(r"^---\n(.*?)\n---\n?", re.S)


def ler(caminho):
    """Devolve (cabeçalho como texto, corpo) de uma nota. Cabeçalho vazio se não houver."""
    with open(caminho, encoding="utf-8") as f:
        t = f.read()
    m = CAB.match(t)
    return (m.group(1), t[m.end():]) if m else ("", t)


def prop(cab, chave, padrao=""):
    """Valor de uma propriedade simples do cabeçalho, sem aspas externas."""
    m = re.search(rf"^{re.escape(chave)}:[ \t]*(.*)$", cab, re.M)
    if not m:
        return padrao
    v = m.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        v = v[1:-1].replace('\\"', '"')
    return v if v != "" else padrao


def secao(corpo, titulo):
    """Texto de uma seção `## titulo` até a próxima `## `."""
    m = re.search(rf"^## {re.escape(titulo)}\n(.*?)(?=^## |\Z)", corpo, re.S | re.M)
    return m.group(1).strip() if m else ""


def sem_link(texto):
    """Troca [[alvo|rótulo]] e [[alvo]] pelo texto e tira marcações simples."""
    t = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", texto)
    t = t.replace("`", "").replace("**", "")
    return re.sub(r"\s+", " ", t).strip()


def chave(s):
    """Forma de comparar nomes: sem acento, minúscula, sem o sufixo ' (estudo)'."""
    s = re.sub(r"\s*\(estudo\)\s*$", "", s.strip(), flags=re.I)
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn").lower()


def notas_md(raiz, pular=()):
    """Caminhos de todas as notas .md sob raiz, pulando pastas que começam com '.' e as de `pular`."""
    pular = [os.path.normpath(p) for p in pular]
    for d, ds, fs in os.walk(raiz):
        ds[:] = [x for x in ds if not x.startswith(".") and os.path.normpath(os.path.join(d, x)) not in pular]
        for f in fs:
            if f.endswith(".md"):
                yield os.path.join(d, f)


def assuntos(c):
    """Lista de assuntos: {nome, nota, pasta, em_andamento}. A nota central tem `tipo: assunto`."""
    saida = []
    for p in notas_md(c["dir_estudo"], pular=[c["dir_revisoes"]]):
        cab, corpo = ler(p)
        if prop(cab, "tipo") != "assunto":
            continue
        nota = os.path.basename(p)[:-3]
        nome = re.sub(r"\s*\(estudo\)\s*$", "", nota)
        andamento = [l[1:].strip() for l in secao(corpo, "Em andamento (retomar daqui)").splitlines() if l.strip().startswith("-") and l.strip() != "-"]
        saida.append({"nome": nome, "nota": nota, "pasta": os.path.dirname(p), "em_andamento": sem_link(andamento[0]) if andamento else ""})
    return sorted(saida, key=lambda a: chave(a["nome"]))


def achar_assunto(c, nome):
    """O assunto cujo nome bate com `nome` (sem acento, sem maiúsculas), ou None."""
    k = chave(nome or "")
    for a in assuntos(c):
        if chave(a["nome"]) == k or chave(os.path.basename(a["pasta"])) == k:
            return a
    return None


def achar_conceito(c, conceito):
    """Caminho da nota de conceito com esse nome, ou None."""
    for p in notas_md(c["dir_estudo"], pular=[c["dir_revisoes"]]):
        if os.path.basename(p)[:-3] == conceito and prop(ler(p)[0], "tipo") == "conceito":
            return p
    return None


def livre(caminho):
    """Primeiro caminho que não existe: nota.md, nota-2.md, nota-3.md..."""
    if not os.path.exists(caminho):
        return caminho
    base, ext = os.path.splitext(caminho)
    n = 2
    while os.path.exists(f"{base}-{n}{ext}"):
        n += 1
    return f"{base}-{n}{ext}"
