from django.db import models
import hashlib
import qrcode
from io import BytesIO
from django.core.files import File
from django.contrib.auth.models import User
from django.db.models import Avg

class Aluno(models.Model):
    professor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alunos')
    nome_completo = models.CharField(max_length=150, verbose_name="Nome Completo")
    matricula = models.CharField(max_length=30, unique=True, verbose_name="Matrícula")
    turma = models.CharField(max_length=50, verbose_name="Turma")
    email = models.EmailField(verbose_name="E-mail")
    foto = models.ImageField(upload_to='alunos/fotos/', blank=True, null=True, verbose_name="Foto/Avatar")
    rendimento = models.DecimalField(max_digits=5, decimal_places=2, default=0.0, verbose_name="Rendimento (%)")
    data_cadastro = models.DateTimeField(auto_now_add=True)
    
    # Novos campos
    senha_hash = models.CharField(max_length=128, blank=True, null=True, verbose_name="Senha/Hash")
    qrcode = models.ImageField(upload_to='alunos/qrcodes/', blank=True, null=True, verbose_name="QR Code")

    @property
    def rendimento(self):
        """
        Calcula o rendimento em porcentagem com base no histórico de jogos.
        Considerando a pontuação máxima de 100 pontos por partida no Modo 60s.
        """
        # Busca todas as partidas do aluno no app modulos
        partidas = self.historicos_jogos.all()
        
        if not partidas.exists():
            return 0.0

        # Calcula a média de pontos obtida
        media_pontos = partidas.aggregate(media=Avg('pontuacao'))['media'] or 0

        # Converte a pontuação em taxa percentual (ex: 70 pts = 70.0%)
        # Caso a pontuação máxima possível seja diferente de 100, ajuste o divisor
        taxa_rendimento = min(100.0, float(media_pontos))
        return round(taxa_rendimento, 1)
    
    def save(self, *args, **kwargs):
        # 1. Gera o hash baseado em nome_completo, turma e matricula
        dados_base = f"{self.nome_completo}-{self.turma}-{self.matricula}"
        self.senha_hash = hashlib.sha256(dados_base.encode('utf-8')).hexdigest()[:12]  # Hash de 12 caracteres

        # 2. Gera a imagem do QR Code contendo os dados do aluno/hash
        qr_content = f"MATRICULA:{self.matricula}|HASH:{self.senha_hash}"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=2,
        )
        qr.add_data(qr_content)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        
        filename = f"qr_{self.matricula}.png"
        self.qrcode.save(filename, File(buffer), save=False)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nome_completo} ({self.turma})"

class Frequencia(models.Model):
    aluno = models.ForeignKey('Aluno', on_delete=models.CASCADE, related_name='presencas')
    professor = models.ForeignKey(User, on_delete=models.CASCADE)
    data_hora = models.DateTimeField(auto_now_add=True)
    observacao = models.CharField(max_length=100, default="Presença via QR Code")

    class Meta:
        ordering = ['-data_hora']

    def __str__(self):
        return f"{self.aluno.nome_completo} - {self.data_hora.strftime('%d/%m/%Y %H:%M')}"