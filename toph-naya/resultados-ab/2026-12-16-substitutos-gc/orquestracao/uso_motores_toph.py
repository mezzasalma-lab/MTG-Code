# Uso dos motores do deck por variante (media por partida, N=10.000, sementes 3.000.000+i): so' contagem de USO da carta/motor, nunca criterio de decisao
# (Regra #7: contagens ilimitadas nao decidem; as metricas limitadas estao em tabela_resumo_toph.md). Le so' dos brutos .json.xz.
# Uso: python3 -I uso_motores_toph.py > ../resumos/uso_motores_toph.txt   (de dentro de orquestracao/)
import lzma, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "..", "dados")
CAMPOS = ["landfall_triggers_fired", "kodama_cheats", "tokens_created", "cards_drawn_extra", "spells_cast_total", "len_battlefield",
          "rock_sac_draws_total", "pain_damage_total", "cast_pay_hand_mutations"]
VARS = ["base", "fellwar_stone", "birds_of_paradise", "ornithopter_of_paradise", "talisman_of_conviction", "lotus_petal", "talisman_of_impulse",
        "chromatic_lantern", "commander_s_sphere", "mind_stone", "control_blank_artifact"]
print("Uso medio por partida (N=10.000). Contagem de uso: nao decide nada.")
for modo in ("padrao", "resiliencia"):
    print(f"\n### {modo}")
    print("variante".ljust(26) + "".join(c[:15].rjust(17) for c in CAMPOS))
    for v in VARS:
        p = os.path.join(DADOS, f"ab_toph_N10000_s3000000_{modo}_{v}.json.xz")
        d = json.load(lzma.open(p))
        x = list(d["variantes"].values())[0]
        n = x["n"]; c = x["campos"]
        linha = v.ljust(26)
        for k in CAMPOS:
            linha += f"{sum(c[k]) / n:17.4f}"
        print(linha)
