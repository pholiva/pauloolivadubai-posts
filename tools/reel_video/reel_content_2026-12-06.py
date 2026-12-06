# Cenas dos reels com vídeo. Cada cena: clipes (fonte, início, fim) em sequência, layout e texto curto.
# Fontes: 'd1','d2','bo' = vídeos oficiais (DAMAC, DAMAC, Binghatti); demais = Pexels (licença livre, ilustrativo).
OFF = '/home/claude/work/dl/official/'
STK = '/home/claude/work/dl/stock/'
SRC = {
    'd1': OFF + 'damac_official_1.mp4', 'd2': OFF + 'damac_official_2.mp4', 'bo': OFF + 'bugatti_official.mp4',
}
for k in ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'b1', 'b2', 'b3', 'n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8']:
    SRC[k] = STK + k + '.mp4'
SRC['d1s'] = STK + 'd1.mp4'
OFFICIAL = {'d1': 'DAMAC', 'd2': 'DAMAC', 'bo': 'Binghatti'}

REELS = {
  '1-damac-islands-2': {
    'word': 'ILHAS', 'credit': 'Vídeo oficial · DAMAC',
    'scenes': [
      {'clips': [('d1', 13.1, 15.2), ('d1', 50.4, 52.4)], 'label': 'Recorde · Dubai', 'cover': True,
       'h': 'R$ 17 bilhões<br>em <em>cinco horas.</em>', 'sub': 'Foi o que a DAMAC vendeu no lançamento do DAMAC Islands 2.'},
      {'clips': [('d1', 26.2, 28.8), ('d1', 51.8, 53.3)], 'label': 'O que aconteceu',
       'h': 'Quase <em>R$ 57 milhões</em><br>por minuto.', 'sub': 'Novembro de 2025: AED 11 bilhões em vendas, cerca de US$ 3 bi.', 'src': 'Fonte: DAMAC · Gulf News'},
      {'clips': [('d1s', 1.0, 6.0)], 'label': 'O detalhe',
       'h': 'O recorde do <em>Guinness</em><br>já era dela.', 'sub': 'Dez 2024: US$ 2,78 bi em 24 horas no DAMAC Islands 1.', 'src': 'Fonte: Guinness World Records', 'img': 'ilustr'},
      {'clips': [('d1', 62.3, 65.2), ('d1', 14.0, 15.2)], 'label': 'Um ano depois',
       'h': 'Mais dinheiro,<br><em>em 5 horas.</em>', 'sub': 'A própria DAMAC passou por cima do recorde dela.'},
      {'clips': [('d1s', 7.0, 11.5)], 'label': 'O produto',
       'h': 'Casa, <em>não torre.</em>', 'sub': 'Villas e townhouses em volta de lagoas, em Dubailand.', 'img': 'mix'},
      {'clips': [('d2', 0.0, 2.1), ('d1', 50.4, 52.4)], 'label': 'O tamanho disso',
       'h': '<em>Um terço</em> do ano<br>numa noite.', 'sub': 'A DAMAC fechou 2025 com AED 36 bilhões em vendas.', 'src': 'Fonte: DAMAC'},
      {'clips': [('d1', 67.4, 68.5), ('n6', 6.0, 9.5)], 'label': 'Papo reto',
       'h': 'Vendido <em>não é</em><br>entregue.', 'sub': 'Entrega prevista pra junho de 2030. Leia o contrato e confira o escrow.'},
      {'clips': [('d1', 0.0, 2.2), ('d2', 2.1, 4.2), ('d1', 13.5, 15.2)], 'label': 'Me chama', 'cta': 'Comenta ILHAS que eu te mando no direct',
       'h': 'Quer entrar no<br><em>próximo?</em>'},
    ],
  },
  '2-bugatti-residences': {
    'word': 'BUGATTI', 'credit': 'Vídeo oficial · Binghatti',
    'scenes': [
      {'clips': [('bo', 94.3, 99.5)], 'label': 'Recorde · Business Bay', 'cover': True,
       'h': 'R$ 853 milhões<br><em>numa cobertura.</em>', 'sub': 'A mais cara já vendida no Oriente Médio.'},
      {'clips': [('bo', 68.6, 71.9), ('bo', 71.9, 75.4)], 'label': 'Bugatti Residences',
       'h': 'No prédio<br><em>do Neymar.</em>', 'sub': 'AED 550 milhões, cerca de US$ 150 mi, em dezembro de 2025.', 'src': 'Fonte: Binghatti · Gulf News'},
      {'clips': [('bo', 60.3, 64.0), ('bo', 58.2, 60.3)], 'label': 'Pra ter noção',
       'h': '<em>4.385 m²</em><br>no céu.', 'sub': 'Mais da metade de um campo oficial de futebol.'},
      {'clips': [('bo', 46.9, 51.4)], 'label': 'Sky Mansion',
       'h': 'O carro<br><em>sobe junto.</em>', 'sub': 'O elevador leva o carro até dentro da cobertura.'},
      {'clips': [('bo', 64.0, 66.7), ('bo', 53.8, 55.0), ('bo', 55.0, 58.2)], 'label': 'Vista',
       'h': 'Piscina privativa,<br><em>vista pro Burj.</em>', 'sub': 'Primeiro residencial com a marca Bugatti no mundo.'},
      {'clips': [('bo', 13.6, 17.1), ('bo', 34.2, 37.6)], 'label': 'Quem já comprou',
       'h': 'Neymar pagou<br><em>AED 200 milhões.</em>', 'sub': 'Em 2024. Andrea Bocelli e Aymeric Laporte também estão lá.', 'src': 'Fonte: Binghatti'},
      {'clips': [('b1', 0.5, 6.0)], 'label': 'Papo reto',
       'h': 'Isso é<br><em>exceção.</em>', 'sub': 'O preço médio de Dubai é quase 6 vezes menor por m².', 'src': 'Fonte: Anarock', 'img': 'ilustr'},
      {'clips': [('b2', 0.2, 6.7)], 'label': 'Me chama', 'cta': 'Comenta BUGATTI que eu te mando o material',
       'h': 'Quer ver<br><em>por dentro?</em>', 'img': 'ilustr'},
    ],
  },
  '3-aman-residences': {
    'word': 'AMAN', 'credit': 'Imagens ilustrativas',
    'scenes': [
      {'clips': [('a2', 0.3, 5.5)], 'label': 'Recorde · Jumeirah', 'cover': True,
       'h': 'R$ 655 milhões<br>num apê <em>que<br>nem existe.</em>', 'sub': '6 quartos na planta, no Aman Residences Dubai.'},
      {'clips': [('a3', 0.3, 5.5)], 'label': 'Os números',
       'h': 'AED 422<br><em>milhões.</em>', 'sub': '2.899 m². A 3ª venda de apê mais cara da história de Dubai.', 'src': 'Fonte: DLD · Gulf News'},
      {'clips': [('a4', 0.2, 5.5)], 'label': 'Na planta',
       'h': 'Bilionário <em>também</em><br>compra na planta.', 'sub': 'Entrega prevista pra 2028.'},
      {'clips': [('a1', 1.0, 6.0)], 'label': '21 dias depois',
       'h': 'Outro apê,<br><em>AED 356 milhões.</em>', 'sub': 'No mesmo prédio.', 'src': 'Fonte: DLD'},
      {'clips': [('a6', 0.5, 7.0)], 'label': 'Onde fica',
       'h': 'No fim do<br><em>Dubai Water Canal.</em>', 'sub': 'Península de Jumeirah, com praia privativa.'},
      {'clips': [('b2', 0.2, 6.7)], 'label': 'O mercado',
       'h': 'Dubai segue<br><em>nº 1</em> do mundo.', 'sub': '86 vendas acima de US$ 10 milhões no 3º tri de 2026.', 'src': 'Fonte: Knight Frank'},
      {'clips': [('b3', 2.0, 8.0)], 'label': 'Papo reto',
       'h': 'Na planta<br><em>tem risco.</em>', 'sub': 'Prazo, contrato e escrow pesam mais que a marca.'},
      {'clips': [('a1', 8.0, 14.5)], 'label': 'Me chama', 'cta': 'Comenta AMAN que eu te explico no direct',
       'h': 'Quer entender<br><em>como funciona?</em>'},
    ],
  },
  '4-naia-island': {
    'word': 'NAIA', 'credit': 'Imagens ilustrativas',
    'scenes': [
      {'clips': [('n5', 1.0, 6.0)], 'label': 'Recorde · Ilha privada', 'cover': True,
       'h': 'R$ 869 milhões<br><em>por um terreno.</em>', 'sub': 'Pra construir uma casa só, na Naïa Island, em Dubai.'},
      {'clips': [('n4', 1.0, 6.0)], 'label': 'Os números',
       'h': 'Três terrenos,<br><em>dois meses.</em>', 'sub': 'Mais de AED 1,1 bilhão em vendas.', 'src': "Fonte: Dubai Sotheby's · The National"},
      {'clips': [('n6', 0.5, 5.5)], 'label': 'O detalhe',
       'h': 'A ilha nem<br><em>estava pronta.</em>', 'sub': 'O aterro só terminou em outubro de 2026.', 'src': 'Fonte: Shamal · Van Oord'},
      {'clips': [('n1', 2.0, 7.0)], 'label': 'Onde fica',
       'h': 'Pertinho do<br><em>Burj Al Arab.</em>', 'sub': 'Entre Umm Suqeim e Jumeirah 3.'},
      {'clips': [('n3', 0.0, 5.1)], 'label': 'O projeto',
       'h': 'O primeiro<br><em>Cheval Blanc</em><br>do Oriente Médio.', 'sub': 'A rede de hotéis da LVMH.'},
      {'clips': [('n7', 2.0, 7.0)], 'label': 'Quem compra',
       'h': 'Comprando<br><em>pra morar.</em>', 'sub': 'Europeus, asiáticos e gente do Golfo.', 'src': "Fonte: Dubai Sotheby's"},
      {'clips': [('n2', 2.0, 7.0)], 'label': 'Papo reto',
       'h': 'Nem todo <em>recorde</em><br>é o que parece.', 'sub': 'O de AED 560 mi pode ter sido a soma de 4 lotes.', 'src': 'Fonte: Arabian Post'},
      {'clips': [('n2', 14.0, 20.5)], 'label': 'Me chama', 'cta': 'Comenta NAIA que eu te mando no direct',
       'h': 'Quer ver<br><em>o mapa?</em>'},
    ],
  },
}
