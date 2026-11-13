from django.db import models
from autentica.models import Aluno

class HistoricoJogo(models.Model):
    MODOS_CHOICES = [
        ('60s', 'Modo 60 Segundos'),
        ('batalha', 'Modo Batalha'),
        ('ditado', 'Ditado Eletrônico'),
    ]

    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='historicos_jogos')
    modo = models.CharField(max_length=20, choices=MODOS_CHOICES, default='60s')
    pontuacao = models.IntegerField(default=0)
    data_jogo = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-pontuacao', '-data_jogo']
        verbose_name = "Histórico de Jogo"
        verbose_name_plural = "Históricos de Jogos"

    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.modo}: {self.pontuacao} pts"