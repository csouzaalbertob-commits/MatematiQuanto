from django import forms
from .models import Aluno

class AlunoForm(forms.ModelForm):
    class Meta:
        model = Aluno
        fields = ['nome_completo', 'email', 'matricula', 'turma', 'foto']
        widgets = {
            'nome_completo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome do estudante'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'aluno@escola.com'}),
            'matricula': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 20261001'}),
            'turma': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 9º Ano A'}),
            'foto': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }