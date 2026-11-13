from datetime import timezone
from urllib.parse import unquote
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.template.loader import get_template
from xhtml2pdf import pisa
import re
import json
from django.http import JsonResponse

from autentica.models import Aluno, Frequencia
from .forms import AlunoForm

app_name = "autentica"


# --- AUTHENTICATION VIEWS ---

class CustomLoginView(LoginView):
    def form_valid(self, form):
        user = form.get_user()
        messages.success(self.request, f"Seja bem-vindo(a), {user.first_name or user.username}!")
        return super().form_valid(form)


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Conta criada com sucesso para {username}! Você já pode fazer login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})


class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, "Você encerrou sua sessão com sucesso!")
        return super().dispatch(request, *args, **kwargs)


# --- DASHBOARD & ALUNO CRUD VIEWS ---

@login_required
def dashboard(request):
    return render(request, 'autentica/dashboard.html')


@login_required
def cadastrar_aluno(request):
    if request.method == 'POST':
        form = AlunoForm(request.POST, request.FILES)
        if form.is_valid():
            aluno = form.save(commit=False)
            aluno.professor = request.user
            aluno.save()
            messages.success(request, f"Aluno {aluno.nome_completo} cadastrado com sucesso!")
            return redirect('autentica:carteirinha_aluno', aluno_id=aluno.id)
    else:
        form = AlunoForm()
    return render(request, 'autentica/cadastrar_aluno.html', {'form': form})


@login_required
def carteirinha_aluno(request, aluno_id):
    """Exibe a carteirinha de estudante individual do aluno."""
    aluno = get_object_or_404(Aluno, id=aluno_id, professor=request.user)
    return render(request, 'autentica/carteirinha.html', {'aluno': aluno})


@login_required
def gerar_carteirinhas_turma_pdf(request, turma_nome):
    """Gera o documento PDF com layout proporcional exato para a turma."""
    turma_decodificada = unquote(turma_nome)
    alunos = Aluno.objects.filter(professor=request.user, turma=turma_decodificada).order_by('nome_completo')
    
    if not alunos.exists():
        return HttpResponse("Nenhum aluno encontrado para esta turma.", status=404)

    # Carrega o template HTML renderizado em PDF
    template = get_template('autentica/carteirinhas_turma_pdf.html')
    html = template.render({'alunos': alunos})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="carteirinhas_turma_{turma_decodificada}.pdf"'

    # Renderiza o PDF via xhtml2pdf
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('Ocorreu um erro ao gerar a impressão em PDF das carteirinhas.', status=500)
        
    return response


@login_required
def listar_alunos(request):
    alunos = Aluno.objects.filter(professor=request.user)\
                          .prefetch_related('historicos_jogos')\
                          .order_by('turma', 'nome_completo')
    return render(request, 'autentica/listar_alunos.html', {'alunos': alunos})


@login_required
def editar_aluno(request, aluno_id):
    aluno = get_object_or_404(Aluno, id=aluno_id, professor=request.user)
    
    if request.method == 'POST':
        form = AlunoForm(request.POST, request.FILES, instance=aluno)
        if form.is_valid():
            form.save()
            messages.success(request, f"Dados do(a) aluno(a) {aluno.nome_completo} atualizados com sucesso!")
            return redirect('autentica:listar_alunos')
    else:
        form = AlunoForm(instance=aluno)
        
    return render(request, 'autentica/editar_alunos.html', {'form': form, 'aluno': aluno})


@login_required
def excluir_aluno(request, aluno_id):
    aluno = get_object_or_404(Aluno, id=aluno_id, professor=request.user)
    
    if request.method == 'POST':
        nome = aluno.nome_completo
        aluno.delete()
        messages.success(request, f"Aluno(a) {nome} foi removido(a) com sucesso.")
        return redirect('autentica:listar_alunos')
        
    return redirect('autentica:listar_alunos')

@login_required
def chamadas_qrcode(request):
    """Renderiza a página com a câmera de escaneamento."""
    return render(request, 'autentica/chamada_qrcode.html')


@login_required
def registrar_presenca_api(request):
    """Endpoint AJAX que processa o QR Code lido e retorna os dados do aluno."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            qr_content = data.get('qr_content', '').strip()

            if not qr_content:
                return JsonResponse({'sucesso': False, 'mensagem': 'Conteúdo do QR Code está vazio.'}, status=400)

            # 1. Extração da matrícula
            matricula = None
            if "MATRICULA:" in qr_content:
                partes = qr_content.split('|')
                for parte in partes:
                    if parte.startswith("MATRICULA:"):
                        matricula = parte.replace("MATRICULA:", "").strip()
                        break
            else:
                matricula = qr_content

            if not matricula:
                return JsonResponse({'sucesso': False, 'mensagem': 'Formato de QR Code inválido.'}, status=400)

            # 2. Busca o aluno (Primeiro no escopo do professor logado; se for 'adm'/superusuario, busca globalmente)
            if request.user.is_superuser:
                aluno = Aluno.objects.filter(matricula=matricula).first()
            else:
                aluno = Aluno.objects.filter(professor=request.user, matricula=matricula).first()

            # Caso não tenha achado e seja um teste, tenta a busca global por matrícula
            if not aluno:
                aluno = Aluno.objects.filter(matricula=matricula).first()

            if not aluno:
                return JsonResponse({
                    'sucesso': False, 
                    'mensagem': f'Aluno com a matrícula "{matricula}" não foi localizado no banco de dados.'
                }, status=404)

            # 3. Registra a frequência
            frequencia = Frequencia.objects.create(
                aluno=aluno,
                professor=request.user
            )

            # Salva o ID do aluno lido na sessão para acesso à tela de Modos
            request.session['aluno_id'] = aluno.id

            foto_url = aluno.foto.url if aluno.foto else None

            return JsonResponse({
                'sucesso': True,
                'mensagem': f'Presença de {aluno.nome_completo} confirmada!',
                'aluno': {
                    'id': aluno.id,
                    'nome': aluno.nome_completo,
                    'turma': aluno.turma,
                    'matricula': aluno.matricula,
                    'foto': foto_url,
                    'horario': frequencia.data_hora.strftime('%H:%M:%S')
                }
            })

        except Exception as e:
            return JsonResponse({'sucesso': False, 'mensagem': f'Erro interno: {str(e)}'}, status=500)

    return JsonResponse({'sucesso': False, 'mensagem': 'Método não permitido.'}, status=405)