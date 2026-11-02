from django import forms
from .models import Exercício, EntregaExercicio, Batalha
from autentica.models import Aluno  # Ajuste para base.models se o model Aluno estiver no app base


class ExercicioForm(forms.ModelForm):
    """Formulário para o professor criar um novo exercício."""
    class Meta:
        model = Exercício
        fields = ['titulo', 'descricao']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Lista de Equações do 2º Grau'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descreva os objetivos, instruções ou enunciei a atividade...'
            }),
        }


class EntregaExercicioForm(forms.ModelForm):
    """Formulário para registrar a nota/entrega de um aluno."""
    class Meta:
        model = EntregaExercicio
        fields = ['aluno', 'nota', 'concluido']
        widgets = {
            'aluno': forms.Select(attrs={'class': 'form-select'}),
            'nota': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0',
                'max': '100',
                'placeholder': 'Ex: 85.5'
            }),
            'concluido': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        # Captura o professor logado passado pela view
        professor = kwargs.pop('professor', None)
        super().__init__(*args, **kwargs)
        if professor:
            # Filtra no dropdown apenas os alunos vinculados ao professor logado
            self.fields['aluno'].queryset = Aluno.objects.filter(professor=professor)


class BatalhaForm(forms.ModelForm):
    """Formulário para registrar um duelo/batalha entre dois alunos."""
    class Meta:
        model = Batalha
        fields = ['aluno1', 'aluno2', 'vencedor', 'pontos_em_jogo']
        widgets = {
            'aluno1': forms.Select(attrs={'class': 'form-select'}),
            'aluno2': forms.Select(attrs={'class': 'form-select'}),
            'vencedor': forms.Select(attrs={'class': 'form-select'}),
            'pontos_em_jogo': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 100'
            }),
        }

    def __init__(self, *args, **kwargs):
        professor = kwargs.pop('professor', None)
        super().__init__(*args, **kwargs)
        if professor:
            # Filtra no dropdown apenas os alunos do professor logado
            queryset_alunos = Aluno.objects.filter(professor=professor)
            self.fields['aluno1'].queryset = queryset_alunos
            self.fields['aluno2'].queryset = queryset_alunos
            self.fields['vencedor'].queryset = queryset_alunos
            self.fields['vencedor'].required = False


from django import forms
from .models import EntregaExercicio

class EnvioExercicioAlunoForm(forms.ModelForm):
    """Formulário para o aluno responder e anexar o arquivo do exercício."""
    class Meta:
        model = EntregaExercicio
        fields = ['comentario', 'arquivo_resposta']
        widgets = {
            'comentario': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Escreva aqui suas observações, dúvidas ou a resolução do exercício...'
            }),
            'arquivo_resposta': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,.pdf,.doc,.docx'
            }),
        }