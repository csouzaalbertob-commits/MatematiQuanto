from django.db import models
from django.contrib.auth.models import User
from autentica.models import Aluno

class Exercício(models.Model):
    professor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercicios_criados')
    titulo = models.CharField(max_length=200, verbose_name="Título do Exercício")
    descricao = models.TextField(verbose_name="Descrição/Enunciado")
    data_criacao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo

class EntregaExercicio(models.Model):
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='entregas')
    exercicio = models.ForeignKey('Exercício', on_delete=models.CASCADE, related_name='entregas')
    arquivo_resposta = models.FileField(
        upload_to='entregas_alunos/', 
        blank=True, 
        null=True, 
        verbose_name="Arquivo da Resposta"
    )
    comentario = models.TextField(blank=True, null=True, verbose_name="Observações do Aluno")
    nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="Nota/Pontuação")
    concluido = models.BooleanField(default=True, verbose_name="Entregue/Concluído")
    data_entrega = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.exercicio.titulo}"

class Batalha(models.Model):
    professor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='batalhas')
    aluno1 = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='batalhas_aluno1')
    aluno2 = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='batalhas_aluno2')
    vencedor = models.ForeignKey(Aluno, on_delete=models.SET_NULL, null=True, blank=True, related_name='vitorias_batalha')
    pontos_em_jogo = models.IntegerField(default=100)
    data_realizacao = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Batalha: {self.aluno1.nome_completo} vs {self.aluno2.nome_completo}"