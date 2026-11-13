import json
import random
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.db.models import Max, F
from autentica.models import Aluno
from .models import HistoricoJogo

app_name = "modulos"

ICONIS_LUDICOS = [
    {'emoji': '🍎', 'nome': 'maçãs'},
    {'emoji': '🍊', 'nome': 'laranjas'},
    {'emoji': '⭐', 'nome': 'estrelas'},
    {'emoji': '🎲', 'nome': 'dados'},
    {'emoji': '🎈', 'nome': 'balões'},
    {'emoji': '🚗', 'nome': 'carrinhos'},
]

def gerar_questao_por_nivel(nivel):
    nivel = int(nivel) if str(nivel).isdigit() else 1
    icone_item = random.choice(ICONIS_LUDICOS)
    emoji = icone_item['emoji']

    # --- 1º ANO: Contagem e Adição/Subtração Lúdica com Imagens ---
    if nivel == 1:
        tipo = random.choice(['contagem', 'adicao_visual'])
        
        if tipo == 'contagem':
            qtd = random.randint(2, 9)
            ans = qtd
            pergunta_texto = f"Quantas {icone_item['nome']} você vê abaixo?"
            visual = {
                'tipo': 'grupo_unico',
                'itens': [emoji] * qtd
            }
        else:
            a, b = random.randint(1, 5), random.randint(1, 4)
            ans = a + b
            pergunta_texto = f"Junte as {icone_item['nome']} e responda:"
            visual = {
                'tipo': 'operacao_visual',
                'grupo_a': [emoji] * a,
                'operador': '+',
                'grupo_b': [emoji] * b
            }

    # --- 2º ANO: Adição/Subtração e Multiplicação com Agrupamentos ---
    elif nivel == 2:
        tipo = random.choice(['agrupamento', 'operacao_mista'])
        
        if tipo == 'agrupamento':
            grupos = random.randint(2, 3)
            itens_por_grupo = random.randint(2, 4)
            ans = grupos * itens_por_grupo
            pergunta_texto = f"Quantas {icone_item['nome']} temos no total?"
            visual = {
                'tipo': 'grupos_multiplos',
                'grupos': [[emoji] * itens_por_grupo for _ in range(grupos)],
                'operador': '×'
            }
        else:
            a, b = random.randint(10, 25), random.randint(5, 15)
            ans = a + b
            pergunta_texto = f"{a} {emoji} + {b} {emoji} = ?"
            visual = {'tipo': 'texto_simples', 'expressao': f"{a} + {b}"}

    # --- 3º ANO: Divisão e Multiplicação Visual + Tabuada ---
    elif nivel == 3:
        op = random.choice(['multi_visual', 'div_visual'])
        
        if op == 'multi_visual':
            a, b = random.randint(2, 5), random.randint(2, 5)
            ans = a * b
            pergunta_texto = f"{a} grupos de {b} {icone_item['nome']}:"
            visual = {
                'tipo': 'grupos_multiplos',
                'grupos': [[emoji] * b for _ in range(a)]
            }
        else:
            b = random.randint(2, 4)
            ans = random.randint(2, 4)
            total = b * ans
            pergunta_texto = f"Divida {total} {icone_item['nome']} igualmente por {b}:"
            visual = {
                'tipo': 'grupo_unico',
                'itens': [emoji] * total
            }

    # --- 4º AO 9º ANO: Questões Numéricas Convencionais ---
    else:
        # Mantém a geração numérica padrão (equações, potenciação, etc.)
        a, b = random.randint(10, 50), random.randint(2, 9)
        ans = a * b
        pergunta_texto = f"Quanto é {a} × {b}?"
        visual = {'tipo': 'texto_simples', 'expressao': f"{a} × {b}"}

    # Opções de resposta
    opcoes = {ans}
    while len(opcoes) < 4:
        errada = max(0, ans + random.choice([-3, -2, -1, 1, 2, 3]))
        opcoes.add(errada)

    lista_opcoes = list(opcoes)
    random.shuffle(lista_opcoes)

    return {
        'pergunta_texto': pergunta_texto,
        'visual': visual,
        'resposta_correta': ans,
        'opcoes': lista_opcoes,
        'nivel': nivel
    }


def obter_questao_api(request):
    """Endpoint AJAX que recebe o nível escolhido via parâmetros da URL."""
    nivel = request.GET.get('nivel', 1)
    questao = gerar_questao_por_nivel(nivel)
    return JsonResponse(questao)

def modo_60s_jogo(request, aluno_id):
    aluno = get_object_or_404(Aluno, id=aluno_id)
    return render(request, 'modulos/modo_60s.html', {'aluno': aluno})

def salvar_pontuacao_api(request):
    """API chamada ao finalizar os 60s para registrar os pontos na tabela modulos_historicojogo."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            aluno_id = data.get('aluno_id')
            pontos = int(data.get('pontos', 0))
            modo = data.get('modo', '60s')

            if not aluno_id:
                return JsonResponse({'sucesso': False, 'mensagem': 'ID do aluno não fornecido.'}, status=400)

            aluno = get_object_or_404(Aluno, id=int(aluno_id))

            # Cria e guarda o registo na base de dados
            historico = HistoricoJogo.objects.create(
                aluno=aluno,
                modo=modo,
                pontuacao=pontos
            )

            return JsonResponse({
                'sucesso': True, 
                'mensagem': f'Pontuação de {pontos} pts salva com sucesso para {aluno.nome_completo}!'
            })

        except Exception as e:
            return JsonResponse({'sucesso': False, 'mensagem': f'Erro ao salvar: {str(e)}'}, status=500)

    return JsonResponse({'sucesso': False, 'mensagem': 'Método não permitido.'}, status=405)


def ranking_turma(request, aluno_id):
    """Exibe o ranking dos melhores alunos da mesma turma no Modo 60s."""
    aluno_atual = get_object_or_404(Aluno, id=aluno_id)

    # Busca os alunos da mesma turma anotando a maior pontuação obtida no Modo 60s
    ranking = (
        Aluno.objects.filter(turma=aluno_atual.turma)
        .annotate(maior_pontuacao=Max(F('historicos_jogos__pontuacao')))
        .filter(maior_pontuacao__isnull=False)
        .order_by('-maior_pontuacao')
    )

    context = {
        'aluno_atual': aluno_atual,
        'turma': aluno_atual.turma,
        'ranking': ranking
    }
    return render(request, 'modulos/ranking_turma.html', context)