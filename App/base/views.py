from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum, Max
from autentica.models import Aluno
from desempenho.models import EntregaExercicio, Batalha
from modulos.models import HistoricoJogo

app_name = "base"

def landing(request):
    # Se o usuário já estiver logado, redireciona direto para o dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'base/landingpage.html')

@login_required
def dashboard(request):
    alunos = Aluno.objects.filter(professor=request.user).prefetch_related('historicos_jogos')

    total_alunos = alunos.count()
    
    if total_alunos > 0:
        rendimentos = [aluno.rendimento for aluno in alunos]
        media_rendimento = sum(rendimentos) / total_alunos
        alunos_em_risco = sum(1 for r in rendimentos if r < 50.0)
    else:
        media_rendimento = 0.0
        alunos_em_risco = 0

    turmas = alunos.values_list('turma', flat=True).distinct()
    dados_turmas = []
    
    for turma in turmas:
        if not turma:
            continue
        
        alunos_turma = alunos.filter(turma=turma)
        
        # Busca a partida de maior pontuação do Modo 60s nesta turma
        melhor_partida = HistoricoJogo.objects.filter(
            aluno__turma=turma,
            modo='60s'
        ).select_related('aluno').order_by('-pontuacao', '-data_jogo').first()

        # Média de pontuação da turma no Modo 60s
        media_pontuacao = HistoricoJogo.objects.filter(
            aluno__turma=turma,
            modo='60s'
        ).aggregate(avg_pts=Avg('pontuacao'))['avg_pts'] or 0

        dados_turmas.append({
            'nome': turma,
            'total_alunos': alunos_turma.count(),
            'melhor_partida': melhor_partida,  # Objeto HistoricoJogo completo
            'media_pontuacao_60s': round(media_pontuacao, 1),
        })

    return render(request, 'base/dashboard.html', {
        'alunos': alunos,
        'total_alunos': total_alunos,
        'media_rendimento': media_rendimento,
        'alunos_em_risco': alunos_em_risco,
        'dados_turmas': dados_turmas,
    })
