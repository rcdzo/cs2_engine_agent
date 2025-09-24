import json
import os
from datetime import datetime
from collections import Counter, defaultdict

# Ler o arquivo JSON
json_path = r'C:\Users\rik_d\OneDrive\Documentos\Projetos\Backend\cs2-analytics\output\the-mongolz-vs-furia-m1-mirage.json'

with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Analisar Round 1
analysis = []
analysis.append('# 📊 Análise Completa do Round 1 - The MongolZ vs FURIA')
analysis.append(f"\n**Mapa:** {data.get('game_info', {}).get('map_name', 'N/A')}")
analysis.append(f"**Data da Análise:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
analysis.append('---\n')

# Informações do Round
rounds = data.get('rounds', [])
round_1 = [r for r in rounds if r['round_num'] == 1][0] if rounds else None

if round_1:
    analysis.append('## 🎮 Informações Gerais do Round')
    analysis.append(f"- **Vencedor:** {round_1.get('winner', 'N/A').upper()}")
    analysis.append(f"- **Razão da Vitória:** {round_1.get('reason', 'N/A').replace('_', ' ').title()}")
    analysis.append(f"- **Duração:** {(round_1['end'] - round_1['start'])/128:.1f} segundos (128 ticks/seg)")
    analysis.append(f"- **Bomba:** {'Plantada no Site ' + round_1.get('bomb_site', '').replace('bombsite_', '').upper() if round_1.get('bomb_site') != 'not_planted' else 'Não plantada'}")
    analysis.append('')

# Estatísticas de Combate
kills = [k for k in data.get('kills', []) if k['round_num'] == 1]
damages = [d for d in data.get('damages', []) if d['round_num'] == 1]

analysis.append('## ⚔️ Estatísticas de Combate\n')
analysis.append(f"**Total de Eliminações:** {len(kills)}")
analysis.append(f"**Total de Eventos de Dano:** {len(damages)}\n")

# Análise de Kills
if kills:
    analysis.append('### 🎯 Sequência de Eliminações')
    for i, kill in enumerate(kills, 1):
        hs = '🎯' if kill.get('headshot') else ''
        weapon_emoji = '🔫' if 'rifle' in kill['weapon'].lower() or 'ak' in kill['weapon'].lower() else '🔪' if 'knife' in kill['weapon'].lower() else '🔸'
        analysis.append(f"{i}. **{kill['attacker_name']}** eliminou **{kill['victim_name']}** com **{kill['weapon']}** {hs}")
        if kill.get('thrusmoke'):
            analysis.append('   - 💨 *Através da fumaça*')
        if kill.get('noscope'):
            analysis.append('   - 🎱 *Sem mira (no-scope)*')
    analysis.append('')

# Performance Individual
kill_count = Counter([k['attacker_name'] for k in kills])
death_count = Counter([k['victim_name'] for k in kills])
damage_dealt = defaultdict(int)
for d in damages:
    if 'attacker_name' in d:
        damage_dealt[d['attacker_name']] += d.get('dmg_health_real', 0)

analysis.append('### 📈 Performance Individual')
analysis.append('\n| Jogador | Eliminações | Mortes | Dano Causado |')
analysis.append('|---------|-------------|---------|--------------|')

# Pegar lista de jogadores
all_players = set()
for k in kills:
    all_players.add(k['attacker_name'])
    all_players.add(k['victim_name'])
for d in damages:
    if 'attacker_name' in d:
        all_players.add(d['attacker_name'])

for player in sorted(all_players):
    k = kill_count.get(player, 0)
    d = death_count.get(player, 0)
    dmg = damage_dealt.get(player, 0)
    analysis.append(f"| {player} | {k} | {d} | {dmg} |")

analysis.append('')

# Granadas Utilizadas
smokes = [s for s in data.get('smokes', []) if s['round_num'] == 1]
infernos = [i for i in data.get('infernos', []) if i['round_num'] == 1]
flashes = [g for g in data.get('grenades', []) if g['round_num'] == 1 and g.get('grenade_type') == 'flashbang']
hes = [g for g in data.get('grenades', []) if g['round_num'] == 1 and g.get('grenade_type') == 'hegrenade']

analysis.append('## 💣 Utilização de Granadas\n')
analysis.append(f"- **Fumaças:** {len(smokes)}")
analysis.append(f"- **Molotovs/Incendiárias:** {len(infernos)}")
analysis.append(f"- **Flashbangs:** {len(flashes)}")
analysis.append(f"- **HE Grenades:** {len(hes)}\n")

if smokes:
    analysis.append('### 💨 Detalhes das Fumaças')
    for i, smoke in enumerate(smokes, 1):
        team = smoke.get('thrower_team', smoke.get('thrower_side', 'N/A'))
        analysis.append(f"{i}. **{smoke['thrower_name']}** ({team}) - Área: {smoke.get('thrower_last_place_name', 'N/A')}")
    analysis.append('')

# Eventos da Bomba
bomb_events = [b for b in data.get('bomb_events', []) if round_1 and b['tick'] >= round_1['start'] and b['tick'] <= round_1['end']]

if bomb_events:
    analysis.append('## 💣 Eventos da Bomba\n')
    for event in bomb_events:
        event_type = event['event'].replace('_', ' ').title()
        if event['event'] == 'plant':
            analysis.append(f"- **{event_type}:** {event['name']} plantou no **Site {event.get('bombsite', 'N/A').upper()}**")
        elif event['event'] == 'explode':
            analysis.append(f"- **{event_type}:** Bomba explodiu!")
        else:
            analysis.append(f"- **{event_type}:** {event['name']}")
    analysis.append('')

# Análise de Armas
weapon_kills = Counter([k['weapon'] for k in kills])
analysis.append('## 🔫 Distribuição de Eliminações por Arma\n')
for weapon, count in weapon_kills.most_common():
    percentage = (count / len(kills)) * 100
    analysis.append(f"- **{weapon}:** {count} eliminações ({percentage:.1f}%)")
analysis.append('')

# Análise de Headshots
hs_count = sum(1 for k in kills if k.get('headshot'))
if kills:
    hs_rate = (hs_count / len(kills)) * 100
    analysis.append('## 🎯 Taxa de Headshot\n')
    analysis.append(f"- **Total de Headshots:** {hs_count}/{len(kills)}")
    analysis.append(f"- **Taxa:** {hs_rate:.1f}%\n")

# Análise de Dano por Região do Corpo
hitgroups = Counter([d.get('hitgroup', 0) for d in damages if d.get('hitgroup')])
hitgroup_names = {1: 'Cabeça', 2: 'Peito', 3: 'Estômago', 4: 'Braço Esq', 5: 'Braço Dir', 6: 'Perna Esq', 7: 'Perna Dir'}

if hitgroups:
    analysis.append('## 🎯 Distribuição de Dano por Região\n')
    for hitgroup, count in hitgroups.most_common():
        region = hitgroup_names.get(hitgroup, f'Região {hitgroup}')
        percentage = (count / len(damages)) * 100
        analysis.append(f"- **{region}:** {count} hits ({percentage:.1f}%)")
    analysis.append('')

# Análise de Economia (baseado em armas usadas)
pistol_kills = sum(1 for k in kills if k['weapon'] in ['glock', 'usp_silencer', 'elite', 'p250', 'tec9', 'fiveseven', 'deagle'])
analysis.append('## 💰 Análise de Economia\n')
analysis.append(f"- **Round Pistol:** {'Sim' if pistol_kills == len(kills) else 'Parcial' if pistol_kills > 0 else 'Não'}")
analysis.append(f"- **Kills com Pistola:** {pistol_kills}/{len(kills)}")

# Análise de Times
t_players = set()
ct_players = set()
for k in kills:
    if k.get('attacker_team') == 't':
        t_players.add(k['attacker_name'])
    elif k.get('attacker_team') == 'ct':
        ct_players.add(k['attacker_name'])
    if k.get('victim_team') == 't':
        t_players.add(k['victim_name'])
    elif k.get('victim_team') == 'ct':
        ct_players.add(k['victim_name'])

# Adicionar informação de times a partir dos eventos de bomba
for event in bomb_events:
    if event.get('team') == 't':
        t_players.add(event['name'])

analysis.append('')

# Conclusão
analysis.append('## 📝 Resumo do Round\n')
if round_1:
    if round_1['winner'] == 't':
        if round_1['reason'] == 'bomb_exploded':
            analysis.append('✅ **Vitória dos Terroristas por explosão da bomba**')
            analysis.append('- A bomba foi plantada com sucesso no Site B e explodiu')
            analysis.append('- Estratégia de execução bem-sucedida')
        elif round_1['reason'] == 'ct_eliminated':
            analysis.append('✅ **Vitória dos Terroristas por eliminação**')
            analysis.append('- Todos os CTs foram eliminados')
            analysis.append('- Domínio completo no confronto direto')
    else:
        if round_1['reason'] == 't_eliminated':
            analysis.append('✅ **Vitória dos Counter-Terrorists por eliminação**')
            analysis.append('- Todos os Terroristas foram eliminados')
            analysis.append('- Defesa bem-sucedida do bombsite')
        elif round_1['reason'] == 'bomb_defused':
            analysis.append('✅ **Vitória dos Counter-Terrorists por defuse**')
            analysis.append('- A bomba foi desarmada com sucesso')
        elif round_1['reason'] == 'time_ran_out':
            analysis.append('✅ **Vitória dos Counter-Terrorists por tempo**')
            analysis.append('- O tempo acabou sem plant da bomba')

# MVP do Round (jogador com mais kills + dano)
mvp_score = {}
for player in all_players:
    score = kill_count.get(player, 0) * 100 + damage_dealt.get(player, 0)
    mvp_score[player] = score

if mvp_score:
    mvp = max(mvp_score, key=mvp_score.get)
    mvp_kills = kill_count.get(mvp, 0)
    mvp_damage = damage_dealt.get(mvp, 0)
    analysis.append('')
    analysis.append(f"### 🏆 MVP do Round: **{mvp}**")
    analysis.append(f"- {mvp_kills} eliminações | {mvp_damage} de dano")

analysis.append('\n---\n')
analysis.append('*Análise gerada automaticamente pelo CS2 Analytics Parser*')
analysis.append(f'*Arquivo: {os.path.basename(json_path)}*')

# Salvar o resultado
output_path = r'C:\Users\rik_d\OneDrive\Documentos\Projetos\Backend\cs2-analytics\analysis\round1_analysis.md'
output = '\n'.join(analysis)

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(output)

print(f"Análise salva com sucesso em: {output_path}")
print(f"Total de linhas: {len(analysis)}")
print(f"Tamanho do arquivo: {len(output)} caracteres")