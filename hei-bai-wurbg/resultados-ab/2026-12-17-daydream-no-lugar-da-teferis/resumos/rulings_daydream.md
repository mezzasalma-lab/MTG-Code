# Rulings do Daydream e do Hei Bai (2026-12-17) conferidos contra o codigo

Fonte: Scryfall, baixado ao vivo em 2026-12-17 (`dados/scryfall/*.json`; `oracle_id` 094c4486-6cae-4268-850e-ff0082e5ad10). O texto do cache (`scryfall-cache/oracle-cache.json`) e o ao vivo sao identicos para o Daydream.

## Daydream — {W} Sorcery (SOS #9, uncommon, 2026-04-24)

```
Exile target creature you control, then return that card to the battlefield under its owner's control with a +1/+1 counter on it.
Flashback {2}{W} (You may cast this card from your graveyard for its flashback cost. Then exile it.)
```

## Rulings (7, todos de 2026-03-20; `has_more` = false)

| # | data | fonte | ruling (literal) | como o simulador trata | teste |
|---|---|---|---|---|---|
| 1 | 2026-03-20 | wotc | A spell cast using flashback will always be exiled afterward, whether it resolves, is countered, or leaves the stack in some other way. | `cast_card(..., from_graveyard=True)` exila a carta ao sair da pilha, resolva ou nao (`FLASHBACK_COSTS`; a copia que volta ao cemiterio nao existe depois do flashback) | teste 5 (flashback exila; nunca volta ao cemiterio) |
| 2 | 2026-03-20 | wotc | You can cast a spell using flashback even if it was somehow put into your graveyard without having been cast. | o simulador so' usa o flashback de um Daydream que JA' foi conjurado antes (a carta so' chega ao cemiterio por conjuracao); o caso 'foi ao cemiterio sem ser conjurado' (descarte) nao e' modelado como linha propria | NAO testado: declarado em `LEIAME.md` (escopo) |
| 3 | 2026-03-20 | wotc | "Flashback [cost]" means "You may cast this card from your graveyard if the resulting spell is an instant or sorcery spell by paying [cost] rather than paying its mana cost" and "If the flashback cost was paid, exile this card instead of putting it anywhere else any time it would leave the stack." | custo alternativo {2}{W} no lugar de {W}; a carta e' exilada em vez de ir para o cemiterio | teste 5 |
| 4 | 2026-03-20 | wotc | You must still follow any timing restrictions and permissions, including those based on the card's type. For instance, you can cast a sorcery using flashback only when you could normally cast a sorcery. | flashback so' na fase principal, em velocidade de feitico (o loop do `main_phase` so' o oferece la') | teste 6 (so' depois de esgotadas as magias da mao) |
| 5 | 2026-03-20 | wotc | To determine the total cost of a spell, start with the mana cost or alternative cost (such as a flashback cost) you're paying, add any cost increases, then apply any cost reductions. The mana value of the spell is determined only by its mana cost, no matter what the total cost to cast the spell was. | MV do Daydream continua 1 (`CARD_DB`: `add("Daydream", 1, ...)`); o custo pago e' 3; gatilhos que leem o MV da magia leem 1 | teste 5 (custo 3) e checagem de `mv` no `CARD_DB` |
| 6 | 2026-03-20 | wotc | If a card with flashback is put into your graveyard during your turn, you can cast it if it's legal to do so before any other player can take any actions. | o flashback pode ser conjurado no mesmo turno em que o Daydream foi ao cemiterio; o simulador conjura o flashback depois de esgotar a mao no mesmo `_cast_loop` do turno | teste 6 |
| 7 | 2026-03-20 | wotc | Auras attached to the exiled permanent will be put into their owners' graveyards. Equipment attached to the exiled permanent will become unattached and remain on the battlefield. Any counters on the exiled permanent will cease to exist. Once the exiled permanent returns, it's considered a new object with no relation to the object that it was. | objeto novo (CR 400.7): Auras caem, contadores somem, `creature_cast_turn` = turno atual (doenca de invocacao CR 302.6), o ETB do comandante repete; **o contador +1/+1 e' so' CONTADO (`daydream_counters_total`), P/T nao e' modelado** | testes 1, 3, 3b (ETB repetido; doenca de invocacao do comandante e do Birds of Paradise) |

## Hei Bai, Forest Guardian — {3}{G} Legendary Creature — Bear Spirit

```
When Hei Bai enters, reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield. Then shuffle.
{W}{U}{B}{R}{G}, {T}: For each legendary enchantment you control, create a 1/1 colorless Spirit creature token with "This token can't block or be blocked by non-Spirit creatures."
```

Rulings do Hei Bai no Scryfall: **0** (`has_more` = False). Sem ruling, valem so' as regras: a reentrada por blink e' um objeto novo (CR 400.7) e o "When Hei Bai enters" dispara de novo (CR 603.6a, lido em `rules-cache/comprehensive-rules.txt`).

