import json
import os
from datetime import datetime
from collections import Counter, defaultdict
import math

def calculate_distance(x1, y1, z1, x2, y2, z2):
    """Calcula a distância entre duas posições 3D"""
    return math.sqrt((x2-x1)**2 + (y2-y1)**2 + (z2-z1)**2)

def analyze_tactical_errors(data, round_num=1):
    """Analisa erros táticos em um round específico"""

    # Filtrar dados do round
    round_data = [r for r in data.get('rounds', []) if r['round_num'] == round_num][0]
    kills = [k for k in data.get('kills', []) if k['round_num'] == round_num]
    damages = [d for d in data.get('damages', []) if d['round_num'] == round_num]
    bomb_events = [b for b in data.get('bomb_events', []) if b['tick'] >= round_data['start'] and b['tick'] <= round_data['end']]
    smokes = [s for s in data.get('smokes', []) if s['round_num'] == round_num]

    blunders = []
    mistakes = []
    inaccuracies = []

    # ANÁLISE DE BLUNDERS (Erros graves que custam o round)

    # 1. Deixar a bomba cair em área perigosa
    bomb_drops = [e for e in bomb_events if e['event'] == 'drop']
    for drop in bomb_drops:
        # Verificar se houve kill logo após o drop
        drop_tick = drop['tick']
        deaths_after_drop = [k for k in kills if k['victim_name'] == drop['name'] and abs(k['tick'] - drop_tick) < 256]  # ~2 segundos
        if deaths_after_drop:
            blunders.append({
                'type': 'BOMB_DROP_DEATH',
                'player': drop['name'],
                'description': f"{drop['name']} largou a bomba e morreu logo em seguida",
                'severity': 'CRITICAL'
            })

    # 2. Morte com vantagem numérica significativa
    # Identificar times baseado nos primeiros eventos
    team_assignment = {}
    for kill in kills[:3]:  # Usar primeiras kills para identificar times
        if kill.get('attacker_side'):
            team_assignment[kill['attacker_name']] = kill['attacker_side']
        if kill.get('victim_side'):
            team_assignment[kill['victim_name']] = kill['victim_side']

    # Expandir assignment baseado em quem matou quem
    for kill in kills:
        attacker = kill['attacker_name']
        victim = kill['victim_name']

        # Se sabemos o time da vítima, o atacante deve ser do time oposto
        if victim in team_assignment:
            victim_team = team_assignment[victim]
            team_assignment[attacker] = 'ct' if victim_team == 't' else 't'
        # Se sabemos o time do atacante, a vítima deve ser do time oposto
        elif attacker in team_assignment:
            attacker_team = team_assignment[attacker]
            team_assignment[victim] = 'ct' if attacker_team == 't' else 't'

    # Rastrear jogadores vivos
    alive_players = set()
    # Inicializar com todos os jogadores únicos
    for kill in kills:
        alive_players.add(kill['attacker_name'])
        alive_players.add(kill['victim_name'])

    # Para cada kill, verificar vantagem numérica ANTES da morte
    for i, kill in enumerate(kills):
        victim = kill['victim_name']
        victim_team = team_assignment.get(victim, 'unknown')

        # Contar vivos ANTES desta morte
        ct_alive = sum(1 for p in alive_players if team_assignment.get(p) == 'ct')
        t_alive = sum(1 for p in alive_players if team_assignment.get(p) == 't')

        # Verificar vantagem do time da vítima ANTES de morrer
        if victim_team == 'ct' and ct_alive - t_alive >= 2:
            blunders.append({
                'type': 'DEATH_WITH_ADVANTAGE',
                'player': victim,
                'description': f"{victim} (CT) morreu com vantagem numérica ({ct_alive}v{t_alive})",
                'severity': 'HIGH'
            })
        elif victim_team == 't' and t_alive - ct_alive >= 2:
            blunders.append({
                'type': 'DEATH_WITH_ADVANTAGE',
                'player': victim,
                'description': f"{victim} (T) morreu com vantagem numérica ({t_alive}v{ct_alive})",
                'severity': 'HIGH'
            })

        # Remover o jogador morto
        alive_players.discard(victim)

    # 3. Plantar bomba e morrer imediatamente
    plants = [e for e in bomb_events if e['event'] == 'plant']
    for plant in plants:
        plant_tick = plant['tick']
        death_after_plant = [k for k in kills if k['victim_name'] == plant['name'] and k['tick'] - plant_tick < 512]  # ~4 segundos
        if death_after_plant:
            blunders.append({
                'type': 'PLANT_AND_DIE',
                'player': plant['name'],
                'description': f"{plant['name']} plantou a bomba mas morreu logo após o plant",
                'severity': 'HIGH'
            })

    # ANÁLISE DE MISTAKES (Erros médios)

    # 1. Não usar granadas disponíveis
    if len(smokes) < 2 and round_num == 1:  # Round pistol geralmente tem poucas smokes
        mistakes.append({
            'type': 'UNDERUTILIZED_UTILITY',
            'team': 'BOTH',
            'description': f"Apenas {len(smokes)} smoke(s) usada(s) no round",
            'severity': 'MEDIUM'
        })

    # 2. Mortes muito rápidas (rush desorganizado)
    early_deaths = [k for k in kills if k['tick'] - round_data['start'] < 1280]  # Primeiros 10 segundos
    if len(early_deaths) >= 3:
        mistakes.append({
            'type': 'DISORGANIZED_RUSH',
            'description': f"{len(early_deaths)} mortes nos primeiros 10 segundos indicam rush desorganizado",
            'severity': 'MEDIUM'
        })

    # 3. Clustered deaths (múltiplas mortes no mesmo local)
    death_positions = defaultdict(list)
    for kill in kills:
        pos_key = (int(kill['victim_X']/500), int(kill['victim_Y']/500))  # Agrupa por área de 500 unidades
        death_positions[pos_key].append(kill['victim_name'])

    for pos, victims in death_positions.items():
        if len(victims) >= 3:
            mistakes.append({
                'type': 'CLUSTERED_DEATHS',
                'description': f"3+ jogadores morreram na mesma área: {', '.join(victims)}",
                'severity': 'MEDIUM'
            })

    # ANÁLISE DE INACCURACIES (Erros leves)

    # 1. Taxa de headshot baixa
    hs_count = sum(1 for k in kills if k.get('headshot'))
    if kills and hs_count / len(kills) < 0.3:  # Menos de 30% de HS
        inaccuracies.append({
            'type': 'LOW_HEADSHOT_RATE',
            'description': f"Taxa de headshot baixa: {(hs_count/len(kills)*100):.1f}%",
            'severity': 'LOW'
        })

    # 2. Dano dado mas sem kill
    damage_without_kill = defaultdict(int)
    for d in damages:
        if 'attacker_name' in d:
            damage_without_kill[d['attacker_name']] += d.get('dmg_health_real', 0)

    kill_count = Counter([k['attacker_name'] for k in kills])

    for player, damage in damage_without_kill.items():
        if damage >= 80 and kill_count.get(player, 0) == 0:
            inaccuracies.append({
                'type': 'DAMAGE_NO_KILL',
                'player': player,
                'description': f"{player} causou {damage} de dano mas não conseguiu kills",
                'severity': 'LOW'
            })

    # 3. Tempo de reação lento (mortes sequenciais rápidas do mesmo jogador)
    multi_kills = defaultdict(list)
    for kill in kills:
        multi_kills[kill['attacker_name']].append(kill['tick'])

    for player, ticks in multi_kills.items():
        if len(ticks) >= 3:
            ticks_sorted = sorted(ticks)
            time_span = (ticks_sorted[-1] - ticks_sorted[0]) / 128  # em segundos
            if time_span < 5:  # 3+ kills em menos de 5 segundos contra o mesmo time
                inaccuracies.append({
                    'type': 'SLOW_REACTION',
                    'description': f"Time permitiu que {player} fizesse {len(ticks)} kills em {time_span:.1f} segundos",
                    'severity': 'LOW'
                })

    return blunders, mistakes, inaccuracies

def generate_tactical_analysis(json_path):
    """Gera análise tática completa do round 1"""

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Análise base
    analysis = []
    analysis.append('# 📊 Análise Tática Completa - Round 1')
    analysis.append('## The MongolZ vs FURIA - de_mirage\n')
    analysis.append(f"**Data da Análise:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    analysis.append('---\n')

    # Informações do Round
    rounds = data.get('rounds', [])
    round_1 = [r for r in rounds if r['round_num'] == 1][0] if rounds else None

    if not round_1:
        return "Erro: Round 1 não encontrado"

    # Informações gerais
    analysis.append('## 🎮 Visão Geral do Round')
    analysis.append(f"- **Vencedor:** {round_1.get('winner', 'N/A').upper()}")
    analysis.append(f"- **Razão:** {round_1.get('reason', 'N/A').replace('_', ' ').title()}")
    analysis.append(f"- **Duração:** {(round_1['end'] - round_1['start'])/128:.1f} segundos")
    analysis.append(f"- **Bomba:** {'Plantada no Site ' + round_1.get('bomb_site', '').replace('bombsite_', '').upper() if round_1.get('bomb_site') != 'not_planted' else 'Não plantada'}\n")

    # Estatísticas de combate
    kills = [k for k in data.get('kills', []) if k['round_num'] == 1]
    damages = [d for d in data.get('damages', []) if d['round_num'] == 1]

    analysis.append('## ⚔️ Estatísticas de Combate')
    analysis.append(f"- **Eliminações:** {len(kills)}")
    analysis.append(f"- **Eventos de Dano:** {len(damages)}\n")

    # Timeline de Kills
    analysis.append('### ⏱️ Timeline de Eliminações')
    for i, kill in enumerate(kills, 1):
        time_in_round = (kill['tick'] - round_1['start']) / 128
        hs = '**[HS]**' if kill.get('headshot') else ''
        analysis.append(f"{i}. `{time_in_round:.1f}s` - **{kill['attacker_name']}** → **{kill['victim_name']}** ({kill['weapon']}) {hs}")
    analysis.append('')

    # ANÁLISE TÁTICA
    blunders, mistakes, inaccuracies = analyze_tactical_errors(data, round_num=1)

    analysis.append('## 🎯 ANÁLISE TÁTICA DETALHADA\n')

    # BLUNDERS
    analysis.append('### 🔴 BLUNDERS (Erros Críticos)')
    if blunders:
        analysis.append('*Erros graves que comprometeram significativamente o round*\n')
        for b in blunders:
            player = f"**{b.get('player', 'TIME')}**" if 'player' in b else "**TIME**"
            analysis.append(f"- {player}: {b['description']}")
            analysis.append(f"  - Severidade: **{b['severity']}**")
    else:
        analysis.append('✅ *Nenhum erro crítico identificado*')
    analysis.append('')

    # MISTAKES
    analysis.append('### 🟡 MISTAKES (Erros Médios)')
    if mistakes:
        analysis.append('*Decisões questionáveis que impactaram negativamente o round*\n')
        for m in mistakes:
            if 'player' in m:
                analysis.append(f"- **{m['player']}**: {m['description']}")
            else:
                analysis.append(f"- {m['description']}")
            analysis.append(f"  - Severidade: **{m['severity']}**")
    else:
        analysis.append('✅ *Nenhum erro médio identificado*')
    analysis.append('')

    # INACCURACIES
    analysis.append('### 🟢 INACCURACIES (Imprecisões)')
    if inaccuracies:
        analysis.append('*Pequenos erros ou oportunidades perdidas*\n')
        for i in inaccuracies:
            if 'player' in i:
                analysis.append(f"- **{i['player']}**: {i['description']}")
            else:
                analysis.append(f"- {i['description']}")
    else:
        analysis.append('✅ *Nenhuma imprecisão significativa*')
    analysis.append('')

    # Performance Individual
    kill_count = Counter([k['attacker_name'] for k in kills])
    death_count = Counter([k['victim_name'] for k in kills])
    damage_dealt = defaultdict(int)
    for d in damages:
        if 'attacker_name' in d:
            damage_dealt[d['attacker_name']] += d.get('dmg_health_real', 0)

    analysis.append('## 📊 Performance Individual\n')
    analysis.append('| Jogador | K | D | ADR | Rating |')
    analysis.append('|---------|---|---|-----|--------|')

    all_players = set()
    for k in kills:
        all_players.add(k['attacker_name'])
        all_players.add(k['victim_name'])

    player_ratings = {}
    for player in sorted(all_players):
        k = kill_count.get(player, 0)
        d = death_count.get(player, 0)
        adr = damage_dealt.get(player, 0)

        # Cálculo simples de rating
        rating = (k * 1.2) - (d * 0.8) + (adr / 100) * 0.5
        rating = max(0.1, min(3.0, rating))  # Limita entre 0.1 e 3.0
        player_ratings[player] = rating

        rating_emoji = '⭐' if rating >= 1.5 else '✅' if rating >= 1.0 else '⚠️'
        analysis.append(f"| {player} | {k} | {d} | {adr} | {rating:.2f} {rating_emoji} |")

    # MVP e LVP
    if player_ratings:
        mvp = max(player_ratings, key=player_ratings.get)
        lvp = min(player_ratings, key=player_ratings.get)

        analysis.append('')
        analysis.append(f"**🏆 MVP:** {mvp} (Rating: {player_ratings[mvp]:.2f})")
        analysis.append(f"**💀 LVP:** {lvp} (Rating: {player_ratings[lvp]:.2f})")

    # Momentos Decisivos
    analysis.append('\n## 🔑 Momentos Decisivos\n')

    # First blood
    if kills:
        fb = kills[0]
        analysis.append(f"**First Blood:** {fb['attacker_name']} → {fb['victim_name']} ({(fb['tick'] - round_1['start'])/128:.1f}s)")

    # Clutches ou aces
    multi_kill_rounds = Counter([k['attacker_name'] for k in kills])
    for player, kill_count in multi_kill_rounds.items():
        if kill_count >= 4:
            analysis.append(f"**🔥 {player}** conseguiu **{kill_count} eliminações** no round!")

    # Trade kills
    trade_kills = []
    for i in range(len(kills) - 1):
        if kills[i+1]['tick'] - kills[i]['tick'] < 256:  # ~2 segundos
            if kills[i+1]['victim_name'] == kills[i]['attacker_name']:
                trade_kills.append((kills[i+1]['attacker_name'], kills[i+1]['victim_name']))

    if trade_kills:
        analysis.append(f"**Trade Kills:** {len(trade_kills)} identificadas")

    # Recomendações
    analysis.append('\n## 💡 Recomendações Táticas\n')

    if blunders:
        analysis.append('### Prioridade Alta')
        analysis.append('- Melhorar coordenação de time para evitar mortes desnecessárias')
        analysis.append('- Trabalhar posicionamento e timing de plantas de bomba')

    if mistakes:
        analysis.append('### Prioridade Média')
        analysis.append('- Aumentar uso de utilidades (granadas)')
        analysis.append('- Evitar rushes desorganizados')
        analysis.append('- Melhorar spacing entre jogadores')

    if inaccuracies:
        analysis.append('### Prioridade Baixa')
        analysis.append('- Treinar mira para aumentar taxa de headshot')
        analysis.append('- Melhorar tempo de reação em retakes')
        analysis.append('- Converter dano em eliminações')

    # Conclusão
    analysis.append('\n## 📝 Conclusão\n')

    total_errors = len(blunders) + len(mistakes) + len(inaccuracies)

    if total_errors == 0:
        analysis.append('✅ **Round executado com excelência tática!**')
    elif len(blunders) > 0:
        analysis.append('⚠️ **Round comprometido por erros críticos que precisam ser corrigidos**')
    elif len(mistakes) > 2:
        analysis.append('⚡ **Round com várias decisões questionáveis que impactaram o resultado**')
    else:
        analysis.append('👍 **Round bem executado com pequenas oportunidades de melhoria**')

    analysis.append('\n---\n')
    analysis.append('*Análise gerada pelo CS2 Tactical Analyzer*')
    analysis.append(f'*Total de erros identificados: {total_errors} ({len(blunders)} críticos, {len(mistakes)} médios, {len(inaccuracies)} leves)*')

    return '\n'.join(analysis)

# Executar análise
if __name__ == "__main__":
    json_path = r'C:\Users\rik_d\OneDrive\Documentos\Projetos\Backend\cs2-analytics\output\the-mongolz-vs-furia-m1-mirage.json'
    output_path = r'C:\Users\rik_d\OneDrive\Documentos\Projetos\Backend\cs2-analytics\analysis\round1_tactical_analysis.md'

    analysis = generate_tactical_analysis(json_path)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(analysis)

    print(f"Analise tatica salva em: {output_path}")
    print(f"Tamanho: {len(analysis)} caracteres")