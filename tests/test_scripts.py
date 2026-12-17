"""Testes dos scripts da skill /estudo sobre um vault de exemplo (nunca o seu vault).

Rode na raiz do repositório:  python3 -m unittest discover -s tests -v
"""
import os, sys, json, shutil, tempfile, unittest, datetime, subprocess, importlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BIN = RAIZ / "skill" / "estudo" / "bin"
EXEMPLO = Path(__file__).resolve().parent / "vault-exemplo"
DIA = datetime.date(2026, 2, 1)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="estudo-teste-"))
        self.vault = self.tmp / "Vault"
        shutil.copytree(EXEMPLO, self.vault)
        self.down = self.tmp / "Downloads"
        self.down.mkdir()
        cfg = {"vault": str(self.vault), "vault_nome": "Vault", "downloads": str(self.down), "max_fila": 15}
        (self.tmp / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        os.environ["ESTUDO_CONFIG"] = str(self.tmp / "config.json")
        if str(BIN) not in sys.path:
            sys.path.insert(0, str(BIN))
        import config, notas, fila, aplicar_revisao, gerar_hoje, importar_resultado
        for m in (config, notas, fila, aplicar_revisao, gerar_hoje, importar_resultado):
            importlib.reload(m)
        self.c = config.carregar()
        self.m = {"fila": fila, "aplicar": aplicar_revisao, "gerar": gerar_hoje, "importar": importar_resultado, "notas": notas}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cab(self, rel):
        return self.m["notas"].ler(self.vault / rel)[0]


class TestFila(Base):
    def test_vencidos_e_ordem(self):
        f = self.m["fila"].montar(self.c, DIA)
        nomes = [i["conceito"] for i in f["itens"]]
        self.assertEqual(set(nomes), {"Aliasing", "Memoização", "because + frase completa"})
        self.assertNotIn("Futuro", nomes)
        self.assertEqual(nomes[0], "Aliasing")  # mais atrasado primeiro

    def test_pergunta_sobe_com_a_caixa(self):
        f = {i["conceito"]: i for i in self.m["fila"].montar(self.c, DIA)["itens"]}
        self.assertTrue(f["Memoização"]["pergunta"].startswith("Explique"))
        self.assertTrue(f["Aliasing"]["pergunta"].startswith("Aplique"))
        self.assertTrue(f["because + frase completa"]["pergunta"].startswith("Compare"))

    def test_explicacao_sua_ou_da_nota(self):
        f = {i["conceito"]: i for i in self.m["fila"].montar(self.c, DIA)["itens"]}
        self.assertEqual(f["Memoização"]["explicacao_tipo"], "sua")
        self.assertEqual(f["Aliasing"]["explicacao_tipo"], "nota")
        self.assertNotIn("**", f["Aliasing"]["explicacao"])
        self.assertIn("a += [4]", f["Aliasing"]["travou"])

    def test_assuntos_licao_e_metas(self):
        f = self.m["fila"].montar(self.c, DIA)
        self.assertEqual([a["nome"] for a in f["assuntos"]], ["Inglês", "Python"])
        self.assertIn("fatorial", f["assuntos"][1]["em_andamento"])
        self.assertEqual(len(f["licoes_hoje"]), 1)
        self.assertEqual(f["metas"], {"piso": 25, "previsivel": 55, "otimista": 85})


class TestAplicar(Base):
    def test_branco_com_certeza(self):
        r = self.m["aplicar"].aplicar(self.c, {"conceito": "Aliasing", "nota": "branco", "conf": 3, "data": "2026-02-01", "resposta": "não lembro"})
        self.assertTrue(r["ok"])
        cab = self.cab("Estudo/Python/Aliasing.md")
        self.assertIn("caixa: 1", cab)
        self.assertIn('proxima: "2026-02-01"', cab)
        self.assertIn("brancos: 1", cab)
        corpo = self.m["notas"].ler(self.vault / "Estudo/Python/Aliasing.md")[1]
        self.assertIn('- 2026-02-01: branco (conf 3), autoavaliação, errou com certeza alta, respondeu: "não lembro"', corpo)

    def test_terceiro_branco_vira_sanguessuga(self):
        self.m["aplicar"].aplicar(self.c, {"conceito": "Memoização", "nota": "branco", "conf": 1, "data": "2026-02-01"})
        self.assertIn("sanguessuga: true", self.cab("Estudo/Python/Memoização.md"))

    def test_lembrei_sobe_e_branco_alto_volta_a_2(self):
        self.m["aplicar"].aplicar(self.c, {"conceito": "Aliasing", "nota": "lembrei", "conf": 2, "data": "2026-02-01"})
        self.assertIn('proxima: "2026-02-17"', self.cab("Estudo/Python/Aliasing.md"))  # caixa 4 = +16
        self.m["aplicar"].aplicar(self.c, {"conceito": "because + frase completa", "nota": "branco", "conf": 2, "data": "2026-02-01"})
        self.assertIn("caixa: 2", self.cab("Estudo/Inglês/because + frase completa.md"))

    def test_conceito_inexistente_nao_mexe(self):
        r = self.m["aplicar"].aplicar(self.c, {"conceito": "Nada", "nota": "lembrei", "data": "2026-02-01"})
        self.assertFalse(r["ok"])


class TestPaginaDoDia(Base):
    def test_pagina_autocontida(self):
        caminho, novo = self.m["gerar"].gerar(self.c, DIA)
        self.assertTrue(novo)
        html = caminho.read_text(encoding="utf-8")
        self.assertEqual(caminho.name, "Hoje 2026-02-01.html")
        self.assertNotIn('<link rel="stylesheet" href="assets', html)
        self.assertNotIn('<script src="assets', html)
        self.assertIn("Domingo, 1 de fevereiro", html)
        dados = html.split('<script id="dados" type="application/json">')[1].split("</script>")[0]
        self.assertEqual(len(json.loads(dados)["itens"]), 3)

    def test_nao_refaz_sem_forcar(self):
        self.m["gerar"].gerar(self.c, DIA)
        _, novo = self.m["gerar"].gerar(self.c, DIA)
        self.assertFalse(novo)
        _, novo = self.m["gerar"].gerar(self.c, DIA, forcar=True)
        self.assertTrue(novo)

    @unittest.skipUnless(shutil.which("node"), "node não instalado")
    def test_js_sem_erro_de_sintaxe(self):
        out = subprocess.run(["node", "--check", str(BIN.parent / "assets" / "revisao.js")], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)


class TestImportar(Base):
    def salvar(self, nome, **extra):
        r = {"formato": "estudo-obsidian/resultado@1", "data": "2026-02-01", "salvo_em": "2026-02-01T07:50", "minutos": 58,
             "meta": "previsivel", "assunto": "Python", "despejo": "Recursão precisa de caso base. Senão a pilha estoura.",
             "revisoes": [{"conceito": "Aliasing", "assunto": "Python", "caixa": 3, "nota": "esforco", "conf": 3, "resposta": "a += muta"},
                          {"conceito": "Memoização", "assunto": "Python", "caixa": 1, "nota": "lembrei", "conf": 2, "resposta": ""}]}
        r.update(extra)
        (self.down / nome).write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")

    def rodar(self):
        from io import StringIO
        import contextlib
        buf = StringIO()
        with contextlib.redirect_stdout(buf):
            self.m["importar"].main([])
        return json.loads(buf.getvalue())

    def test_importa_registro_sessao_e_arquiva(self):
        self.salvar("estudo-resultado-2026-02-01.json")
        saida = self.rodar()
        self.assertEqual(saida[0]["aplicadas"], 2)
        reg = self.vault / "Estudo/Revisões/Revisão 2026-02-01.md"
        ses = self.vault / "Estudo/Python/Sessão 2026-02-01 Python.md"
        self.assertTrue(reg.exists() and ses.exists())
        cab, corpo = self.m["notas"].ler(reg)
        self.assertIn("tipo: revisao", cab)
        self.assertIn("meta: previsivel", cab)
        self.assertIn("| [[Aliasing]] | com esforço | 3 | 3→3 | a += muta |", corpo)
        cab_s, corpo_s = self.m["notas"].ler(ses)
        self.assertIn('assunto: "[[Python (estudo)]]"', cab_s)
        self.assertIn("horas: 0.97", cab_s)
        self.assertIn('resumo: "Recursão precisa de caso base."', cab_s)
        self.assertIn("Senão a pilha estoura.", corpo_s)
        self.assertIn("caixa: 2", self.cab("Estudo/Python/Memoização.md"))
        self.assertFalse(list(self.down.glob("*.json")))
        self.assertTrue((self.vault / "Estudo/Revisões/dados/estudo-resultado-2026-02-01.json").exists())

    def test_vale_o_ultimo_salvo_e_nao_importa_duas_vezes(self):
        self.salvar("estudo-resultado-2026-02-01.json", salvo_em="2026-02-01T07:30", minutos=10)
        self.salvar("estudo-resultado-2026-02-01 (1).json", salvo_em="2026-02-01T07:55", minutos=56)
        saida = self.rodar()
        self.assertEqual(saida[0]["minutos"], 56)
        self.salvar("estudo-resultado-2026-02-01 (2).json", salvo_em="2026-02-01T07:55", minutos=56)
        self.assertEqual(self.rodar()[0].get("pulado"), "já importado")


if __name__ == "__main__":
    unittest.main()


class TestHorario(Base):
    def test_sem_horario_a_pagina_nao_cita_hora(self):
        caminho, _ = self.m["gerar"].gerar(self.c, DIA)
        self.assertIn("Na próxima tarefa diária ou no próximo", caminho.read_text(encoding="utf-8"))

    def test_horario_aparece_e_formato_errado_para(self):
        import config
        cfg = json.loads(Path(os.environ["ESTUDO_CONFIG"]).read_text(encoding="utf-8"))
        cfg["hora_inicio"] = "21:30"
        Path(os.environ["ESTUDO_CONFIG"]).write_text(json.dumps(cfg), encoding="utf-8")
        caminho, _ = self.m["gerar"].gerar(config.carregar(), DIA, forcar=True)
        self.assertIn("Na próxima tarefa diária (21h30)", caminho.read_text(encoding="utf-8"))
        cfg["hora_inicio"] = "7h"
        Path(os.environ["ESTUDO_CONFIG"]).write_text(json.dumps(cfg), encoding="utf-8")
        with self.assertRaises(SystemExit):
            config.carregar()


class TestAnotacoes(Base):
    def setUp(self):
        super().setUp()
        import anotacoes
        self.a = importlib.reload(anotacoes)
        self.pasta = self.vault / "Estudo" / "Python"
        (self.pasta / "Livre.md").write_text("texto sem cabeçalho\n", encoding="utf-8")
        (self.pasta / "Desenho.md").write_text("---\n\nexcalidraw-plugin: parsed\ntags: [excalidraw]\n\n---\n# Excalidraw Data\n", encoding="utf-8")
        (self.pasta / "Vazia.md").write_text("\n", encoding="utf-8")
        (self.pasta / "CLAUDE.md").write_text("regras\n", encoding="utf-8")

    def test_lista_so_anotacoes_e_desenhos(self):
        n = {i["nota"]: i for i in self.a.listar(self.c, "python")}
        self.assertEqual(set(n), {"Livre", "Desenho"})
        self.assertTrue(n["Desenho"]["desenho"])

    def test_marcar_preserva_o_texto_e_reabre_quando_muda(self):
        p = self.pasta / "Livre.md"
        self.assertTrue(self.a.marcar(self.c, "Livre")["ok"])
        cab, corpo = self.m["notas"].ler(p)
        self.assertEqual(corpo, "texto sem cabeçalho\n")
        self.assertIn("tipo: anotacao", cab)
        self.assertNotIn("Livre", [i["nota"] for i in self.a.listar(self.c)])
        depois = datetime.datetime.now().timestamp() + 600
        os.utime(p, (depois, depois))
        self.assertIn("Livre", [i["nota"] for i in self.a.listar(self.c)])

    def test_nao_marca_desenho(self):
        antes = (self.pasta / "Desenho.md").read_bytes()
        self.assertFalse(self.a.marcar(self.c, "Desenho")["ok"])
        self.assertEqual(antes, (self.pasta / "Desenho.md").read_bytes())
