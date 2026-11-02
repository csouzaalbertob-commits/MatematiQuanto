from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum
from autentica.models import Aluno
from desempenho.models import EntregaExercicio, Batalha

app_name = "base"

def landing(request):
    # Se o usuário já estiver logado, redireciona direto para o dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'base/landingpage.html')

@login_required
def dashboard(request):
    # Consulta a lista de alunos vinculados ao professor logado
    alunos = Aluno.objects.filter(professor=request.user).order_by('-data_cadastro')
    total_alunos = alunos.count()

    media_rendimento_val = alunos.aggregate(Avg('rendimento'))['rendimento__avg'] or 0.0
    media_rendimento = f"{media_rendimento_val:.1f}%"

    exercicios_entregues = EntregaExercicio.objects.filter(aluno__professor=request.user, concluido=True).count()
    alunos_risco = alunos.filter(rendimento__lt=60.0).count()
    total_batalhas = Batalha.objects.filter(professor=request.user).count()

    context = {
        'alunos': alunos,  # <-- Passado para renderizar a lista no template
        'total_alunos': total_alunos,
        'media_rendimento': media_rendimento,
        'exercicios_entregues': exercicios_entregues,
        'alunos_risco': alunos_risco,
        'total_batalhas': total_batalhas,
    }
    return render(request, 'base/dashboard.html', context)

