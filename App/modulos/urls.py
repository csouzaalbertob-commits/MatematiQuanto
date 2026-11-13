from django.urls import path
from . import views

app_name = "modulos"

urlpatterns = [
    path('modo-60s/<int:aluno_id>/', views.modo_60s_jogo, name='modo_60s_jogo'),
    path('api/salvar-pontuacao/', views.salvar_pontuacao_api, name='salvar_pontuacao_api'),
    path('ranking/<int:aluno_id>/', views.ranking_turma, name='ranking_turma'),
    path('api/obter-questao/', views.obter_questao_api, name='obter_questao_api'),
    path('api/salvar-pontuacao/', views.salvar_pontuacao_api, name='salvar_pontuacao_api'),
]