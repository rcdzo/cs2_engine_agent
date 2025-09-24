# Documentação das Propriedades do JSON - CS2 Demo Parser

## 📋 Visão Geral

Esta documentação explica o significado de **cada propriedade** encontrada no arquivo JSON gerado pelo parser de demos CS2.

---

## 🗂️ Estrutura Principal do JSON

### `metadata` (Metadados do Parsing)
- **`demo_file`** - Nome do arquivo .dem original
- **`demo_path`** - Caminho completo para o arquivo
- **`parse_timestamp`** - Data/hora quando o parsing foi realizado
- **`parser_version`** - Versão do parser utilizado

### `game_info` (Informações do Servidor/Jogo)
- **`map_name`** - Nome do mapa (ex: de_mirage)
- **`server_name`** - Nome do servidor onde a partida foi jogada
- **`network_protocol`** - Versão do protocolo de rede
- **`game_directory`** - Diretório do jogo no servidor
- **`demo_version_name`** - Versão do formato de demo
- **`client_name`** - Nome do cliente que gravou (geralmente SourceTV Demo)

### `statistics` (Estatísticas Gerais)
- **`total_rounds`** - Número total de rounds na partida
- **`total_kills`** - Número total de eliminações
- **`total_damages`** - Número total de eventos de dano
- **`total_bomb_events`** - Número total de eventos relacionados à bomba
- **`total_shots`** - Número total de tiros disparados
- **`total_footsteps`** - Número total de passos registrados

---

## 🎯 Objetos `kills` (Eliminações)

### Identificação
- **`tick`** - Momento exato do jogo quando a kill ocorreu
- **`round_num`** - Número do round (1-30)
- **`attacker_name`** - Nome do jogador que fez a kill
- **`victim_name`** - Nome do jogador que foi eliminado

### Informações da Arma
- **`weapon`** - Nome da arma usada (ex: ak47, awp, glock)
- **`headshot`** - Se foi headshot (true/false)
- **`penetrated_objects`** - Número de objetos atravessados pela bala
- **`weapon_fauxitemid`** - ID interno da skin da arma
- **`weapon_itemid`** - ID do item da arma
- **`weapon_originalowner_xuid`** - ID original do dono da arma

### Posicionamento
- **`attacker_X`**, **`attacker_Y`**, **`attacker_Z`** - Coordenadas 3D do atacante
- **`victim_X`**, **`victim_Y`**, **`victim_Z`** - Coordenadas 3D da vítima

### Contexto da Kill
- **`assistedflash`** - Se houve assistência de flashbang (true/false)
- **`attacker_blind_duration`** - Duração do cegamento do atacante
- **`noscope`** - Se foi kill sem mira (true/false)
- **`thrusmoke`** - Se foi kill através de fumaça (true/false)
- **`revenge`** - Se foi uma kill de vingança contra quem te matou antes

### Informações dos Jogadores
- **`attacker_steamid`** - Steam ID do atacante
- **`victim_steamid`** - Steam ID da vítima
- **`attacker_team`** - Time do atacante (CT/T)
- **`victim_team`** - Time da vítima (CT/T)

### Assistência
- **`assister_X`**, **`assister_Y`**, **`assister_Z`** - Coordenadas do jogador que deu assist
- **`assister_name`** - Nome do jogador que assistiu
- **`assister_steamid`** - Steam ID do assistente

---

## 💥 Objetos `damages` (Danos)

### Básico
- **`tick`** - Momento do dano
- **`round_num`** - Round onde ocorreu
- **`attacker_name`** - Quem causou o dano
- **`victim_name`** - Quem recebeu o dano

### Valores de Dano
- **`dmg_health_real`** - Dano real causado à vida
- **`dmg_armor_real`** - Dano real causado à armadura
- **`armor`** - Armadura restante após o dano

### Arma e Localização
- **`weapon`** - Arma que causou o dano
- **`hitgroup`** - Parte do corpo atingida (1=cabeça, 2=peito, etc.)
- **`attacker_X`**, **`attacker_Y`**, **`attacker_Z`** - Posição de quem causou dano
- **`victim_X`**, **`victim_Y`**, **`victim_Z`** - Posição de quem recebeu dano

### Identificação
- **`attacker_steamid`** - Steam ID do atacante
- **`victim_steamid`** - Steam ID da vítima

---

## 🏁 Objetos `rounds` (Rounds)

### Timing
- **`round_num`** - Número do round
- **`start`** - Tick de início do round
- **`freeze_end`** - Tick do fim do freeze time
- **`end`** - Tick do fim do round

### Resultado
- **`winner`** - Quem ganhou (CT/T)
- **`reason`** - Motivo da vitória (bomb_exploded, time_ran_out, etc.)
- **`bomb_plant`** - Tick quando a bomba foi plantada (null se não foi)
- **`bomb_site`** - Local onde foi plantada (A/B ou not_planted)

---

## 💣 Objetos `bomb_events` (Eventos da Bomba)

### Básico
- **`tick`** - Momento do evento
- **`event`** - Tipo do evento (plant, defuse, drop, pickup, explode)
- **`name`** - Nome do jogador envolvido
- **`steamid`** - Steam ID do jogador

### Localização
- **`X`**, **`Y`**, **`Z`** - Coordenadas onde ocorreu o evento
- **`bombsite`** - Site da bomba (A/B/null)

---

## 💨 Objetos `smokes` (Granadas de Fumaça)

### Identificação
- **`entity_id`** - ID único da granada
- **`start_tick`** - Quando começou a fazer fumaça
- **`end_tick`** - Quando parou de fazer fumaça

### Lançador
- **`thrower_name`** - Nome de quem lançou
- **`thrower_steamid`** - Steam ID de quem lançou
- **`thrower_X`**, **`thrower_Y`**, **`thrower_Z`** - Posição de onde foi lançada
- **`thrower_team`** - Time de quem lançou

### Posição Final
- **`X`**, **`Y`**, **`Z`** - Onde a granada parou e fez fumaça

### Contexto
- **`round_num`** - Round onde foi lançada
- **`thrower_last_place_name`** - Nome da área onde estava o lançador

---

## 🔥 Objetos `infernos` (Molotovs/Incendiárias)

### Estrutura Similar aos Smokes
- **`entity_id`** - ID único da granada
- **`start_tick`** - Início do fogo
- **`end_tick`** - Fim do fogo
- **`thrower_name`** - Quem lançou
- **`X`**, **`Y`**, **`Z`** - Onde o fogo apareceu

---

## 🎯 Objetos `shots` (Tiros Disparados)

### Básico
- **`tick`** - Momento do tiro
- **`weapon`** - Arma usada
- **`player_name`** - Quem atirou
- **`player_steamid`** - Steam ID do atirador

### Posição e Contexto
- **`player_X`**, **`player_Y`**, **`player_Z`** - Posição do atirador
- **`player_last_place_name`** - Área onde estava
- **`round_num`** - Round do tiro
- **`silenced`** - Se a arma estava silenciada (true/false)

---

## 👣 Objetos `footsteps` (Passos)

### Movimento
- **`tick`** - Momento do passo
- **`player_name`** - Nome do jogador
- **`step`** - Se foi um passo audível (true/false)
- **`duration`** - Duração do som do passo
- **`radius`** - Raio de audição do passo

### Posição e Status
- **`player_X`**, **`player_Y`**, **`player_Z`** - Posição do jogador
- **`player_health`** - Vida do jogador
- **`player_last_place_name`** - Área onde estava
- **`player_steamid`** - Steam ID do jogador

---

## 🎯 Objetos `grenades` (Trajetórias)

### Movimento
- **`tick`** - Momento específico da trajetória
- **`entity_id`** - ID da granada
- **`grenade_type`** - Tipo (flashbang, hegrenade, smokegrenade, etc.)
- **`X`**, **`Y`**, **`Z`** - Posição atual da granada

### Lançador
- **`thrower_steamid`** - Quem lançou
- **`thrower`** - Nome de quem lançou
- **`round_num`** - Round onde foi lançada

---

## 🕒 Objetos `ticks` (Estados do Jogo)

### Estado Básico
- **`tick`** - Número do tick
- **`steamid`** - Steam ID do jogador
- **`name`** - Nome do jogador
- **`round_num`** - Round atual

*Nota: Os ticks contêm muito mais informações como posições, vida, armadura, etc., mas são limitados a 1000 entradas para evitar arquivos gigantes.*

---

## 👥 Objetos `players` (Lista de Jogadores)

### Identificação
- **`name`** - Nome do jogador
- **`steamId`** - Steam ID único
- **`team`** - Time (CT/T/null)

---

## 🎮 Valores Comuns

### Times
- **`CT`** - Counter-Terrorists (lado defensor)
- **`T`** - Terrorists (lado atacante)

### Hitgroups (Partes do Corpo)
- **`1`** - Cabeça
- **`2`** - Peito
- **`3`** - Estômago
- **`4`** - Braço esquerdo
- **`5`** - Braço direito
- **`6`** - Perna esquerda
- **`7`** - Perna direita

### Coordenadas
- **`X`**, **`Y`** - Posição horizontal no mapa
- **`Z`** - Altura (elevação)

---

*Esta documentação cobre todas as principais propriedades encontradas no JSON de saída do parser CS2.*