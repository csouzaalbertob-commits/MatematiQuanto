from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from autentica.models import Aluno
from .models import Exercício, EntregaExercicio, Batalha
from .forms import ExercicioForm, EntregaExercicioForm, BatalhaForm, EnvioExercicioAlunoForm


# --- 1. GESTÃO DE EXERCÍCIOS ---

@login_required
def criar_exercicio(request):
    """Permite ao professor criar um novo exercício/atividade."""
    if request.method == 'POST':
        form = ExercicioForm(request.POST)
        if form.is_valid():
            exercicio = form.save(commit=False)
            exercicio.professor = request.user
            exercicio.save()
            messages.success(request, f"Exercício '{exercicio.titulo}' criado com sucesso!")
            return redirect('desempenho:listar_exercicios')
    else:
        form = ExercicioForm()

    return render(request, 'desempenho/criar_exercicio.html', {'form': form})


@login_required
def listar_exercicios(request):
    """Lista todos os exercícios criados pelo professor logado."""
    exercicios = Exercício.objects.filter(professor=request.user).order_by('-data_criacao')
    return render(request, 'desempenho/listar_exercicios.html', {'exercicios': exercicios})

@login_required
def editar_exercicio(request, exercicio_id):
    """Permite ao professor editar um exercício existente."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id, professor=request.user)
    
    if request.method == 'POST':
        form = ExercicioForm(request.POST, instance=exercicio)
        if form.is_valid():
            form.save()
            messages.success(request, f"Exercício '{exercicio.titulo}' atualizado com sucesso!")
            return redirect('desempenho:listar_exercicios')
    else:
        form = ExercicioForm(instance=exercicio)

    return render(request, 'desempenho/editar_exercicio.html', {'form': form, 'exercicio': exercicio})

@login_required
def excluir_exercicio(request, exercicio_id):
    """Permite ao professor excluir um exercício existente."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id, professor=request.user)
    
    if request.method == 'POST':
        exercicio.delete()
        messages.success(request, f"Exercício '{exercicio.titulo}' excluído com sucesso!")
        return redirect('desempenho:listar_exercicios')

    return render(request, 'desempenho/excluir_exercicio.html', {'exercicio': exercicio})

@login_required
def registrar_entrega(request, exercicio_id):
    """Permite ao professor registrar a entrega/nota de um exercício para um aluno."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id, professor=request.user)
    
    if request.method == 'POST':
        form = EntregaExercicioForm(request.POST, professor=request.user)
        if form.is_valid():
            entrega = form.save(commit=False)
            entrega.exercicio = exercicio
            entrega.save()
            messages.success(request, f"Entrega registrada com sucesso para {entrega.aluno.nome_completo}!")
            return redirect('desempenho:listar_exercicios')
    else:
        form = EntregaExercicioForm(professor=request.user)

    return render(request, 'desempenho/registrar_entrega.html', {
        'form': form,
        'exercicio': exercicio
    })

@login_required
def minhas_entregas(request):
    """Lista de exercícios e histórico de respostas do próprio aluno."""
    aluno = get_object_or_404(Aluno, email=request.user.email)
    entregas = EntregaExercicio.objects.filter(aluno=aluno).order_by('-data_entrega')
    return render(request, 'desempenho/minhas_entregas.html', {'entregas': entregas})

# --- 2. LANÇAMENTO DE NOTAS / ENTREGAS ---

@login_required
def registrar_entrega(request, exercicio_id):
    """Lança a entrega/nota de um exercício para um aluno e atualiza a média dele."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id, professor=request.user)
    
    if request.method == 'POST':
        form = EntregaExercicioForm(request.POST, professor=request.user)
        if form.is_valid():
            entrega = form.save(commit=False)
            entrega.exercicio = exercicio
            entrega.save()
            
            # Recalcula e atualiza o rendimento médio do aluno
            aluno = entrega.aluno
            entregas_aluno = EntregaExercicio.objects.filter(aluno=aluno)
            if entregas_aluno.exists():
                media = sum(e.nota for e in entregas_aluno if e.nota is not None) / entregas_aluno.count()
                aluno.rendimento = media
                aluno.save()

            messages.success(request, f"Nota lançada com sucesso para {aluno.nome_completo}!")
            return redirect('desempenho:listar_exercicios')
    else:
        form = EntregaExercicioForm(professor=request.user)

    return render(request, 'desempenho/registrar_entrega.html', {
        'form': form,
        'exercicio': exercicio
    })

def detalhes_exercicio(request, exercicio_id):
    """Exibe o enunciado e lista todos os materiais entregues pelos alunos."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id, professor=request.user)
    
    # Busca todas as entregas feitas para este exercício
    entregas = EntregaExercicio.objects.filter(exercicio=exercicio).select_related('aluno')

    context = {
        'exercicio': exercicio,
        'entregas': entregas,
    }
    return render(request, 'desempenho/detalhes_exercicio.html', context)

@login_required
def enviar_resposta_exercicio(request, exercicio_id):
    """Permite ao aluno responder o exercício e enviar o arquivo de resolução."""
    exercicio = get_object_or_404(Exercício, id=exercicio_id)
    
    # Tenta buscar o perfil de Aluno vinculado ao e-mail do usuário logado
    aluno = Aluno.objects.filter(email=request.user.email).first()
    
    # Caso não encontre um perfil de Aluno (ex: o professor tentando acessar)
    if not aluno:
        messages.warning(
            request, 
            "Você está conectado com uma conta que não possui perfil de aluno cadastrado."
        )
        return redirect('desempenho:listar_exercicios')

    # Busca ou cria a entrega associada a este aluno e exercício
    entrega, created = EntregaExercicio.objects.get_or_create(
        aluno=aluno,
        exercicio=exercicio
    )

    if request.method == 'POST':
        form = EnvioExercicioAlunoForm(request.POST, request.FILES, instance=entrega)
        if form.is_valid():
            entrega = form.save(commit=False)
            entrega.concluido = True
            entrega.save()
            messages.success(request, f"Sua resposta para '{exercicio.titulo}' foi enviada com sucesso!")
            return redirect('desempenho:minhas_entregas')
    else:
        form = EnvioExercicioAlunoForm(instance=entrega)

    context = {
        'exercicio': exercicio,
        'form': form,
        'entrega': entrega,
    }
    return render(request, 'desempenho/enviar_resposta.html', context)

#=== tela de modos
def modos_aprendizado(request, aluno_id=None):
    """Exibe os modos de jogo/aprendizado do aluno após o escaneamento."""
    # Se o ID for passado na URL (ex: via escaneamento do QR Code)
    if aluno_id:
        aluno = get_object_or_404(Aluno, id=aluno_id)
        request.session['aluno_id'] = aluno.id  # Salva na sessão
    else:
        # Tenta pegar pela sessão ativa ou pelo usuário logado
        aluno_session_id = request.session.get('aluno_id')
        if aluno_session_id:
            aluno = get_object_or_404(Aluno, id=aluno_session_id)
        else:
            aluno = Aluno.objects.filter(email=request.user.email).first()

    if not aluno:
        return redirect('autentica:chamada_qrcode')

    return render(request, 'desempenho/modos_aprendizado.html', {'aluno': aluno})

# --- 3. BATALHAS MATEMÁTICAS ---

@login_required
def criar_batalha(request):
    """Registra um duelo/batalha entre dois alunos e define o vencedor."""
    if request.method == 'POST':
        form = BatalhaForm(request.POST, professor=request.user)
        if form.is_valid():
            batalha = form.save(commit=False)
            batalha.professor = request.user
            
            # Validação: Aluno não pode batalhar contra si mesmo
            if batalha.aluno1 == batalha.aluno2:
                messages.error(request, "Selecione dois alunos diferentes para a batalha.")
            else:
                batalha.save()
                messages.success(
                    request, 
                    f"Batalha entre {batalha.aluno1.nome_completo} e {batalha.aluno2.nome_completo} registrada!"
                )
                return redirect('desempenho:listar_batalhas')
    else:
        form = BatalhaForm(professor=request.user)

    return render(request, 'desempenho/criar_batalha.html', {'form': form})


@login_required
def listar_batalhas(request):
    """Exibe o histórico de batalhas e o ranking dos campeões."""
    batalhas = Batalha.objects.filter(professor=request.user).order_by('-data_realizacao')
    return render(request, 'desempenho/listar_batalhas.html', {'batalhas': batalhas})

@login_required
def selecao_batalha(request, aluno_id):
    """Exibe o menu para o aluno escolher a modalidade de Batalha."""
    aluno = get_object_or_404(Aluno, id=aluno_id)
    
    context = {
        'aluno': aluno,
    }
    return render(request, 'desempenho/selecao_batalha.html', context)

@login_required
def detalhes_batalha(request, batalha_id):
    """Exibe os detalhes de uma batalha específica."""
    batalha = get_object_or_404(Batalha, id=batalha_id, professor=request.user)
    return render(request, 'desempenho/detalhes_batalha.html', {'batalha': batalha})