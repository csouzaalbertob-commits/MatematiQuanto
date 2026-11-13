from django.urls import path, include
from desempenho.views import (criar_exercicio, listar_exercicios, registrar_entrega,
                              criar_batalha, listar_batalhas, editar_exercicio, 
                              excluir_exercicio, detalhes_exercicio, enviar_resposta_exercicio, minhas_entregas,
                              modos_aprendizado, selecao_batalha, detalhes_batalha)

app_name = "desempenho"

urlpatterns = [
    # Exercícios
    path('exercicios/', listar_exercicios, name='listar_exercicios'),
    path('exercicios/novo/', criar_exercicio, name='criar_exercicio'),
    path('exercicios/<int:exercicio_id>/entrega/', registrar_entrega, name='registrar_entrega'),
    path('exercicios/<int:exercicio_id>/editar/', editar_exercicio, name='editar_exercicio'),
    path('exercicios/<int:exercicio_id>/excluir/', excluir_exercicio, name='excluir_exercicio'),
    path('exercicios/<int:exercicio_id>/detalhes/', detalhes_exercicio, name='detalhes_exercicio'),
    # Rotas do Aluno
    path('exercicios/<int:exercicio_id>/responder/', enviar_resposta_exercicio, name='enviar_resposta'),
    path('minhas-entregas/', minhas_entregas, name='minhas_entregas'),
    # Modos de Aprendizado
    path('modos/', modos_aprendizado, name='modos_aprendizado'),
    path('modos/<int:aluno_id>/', modos_aprendizado, name='modos_aprendizado_aluno'),

    # Batalhas
    path('batalha/selecao/<int:aluno_id>/', selecao_batalha, name='selecao_batalha'),
    path('batalha/<int:batalha_id>/', detalhes_batalha, name='detalhes_batalha'),

    path('batalhas/', listar_batalhas, name='listar_batalhas'),
    path('batalhas/nova/', criar_batalha, name='criar_batalha'),
]