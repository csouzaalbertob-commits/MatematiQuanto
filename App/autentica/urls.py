from django.urls import include, path
from django.contrib.auth import views as auth_views
from autentica.views import (CustomLoginView, CustomLogoutView, register, dashboard,
                            cadastrar_aluno, listar_alunos, editar_aluno, excluir_aluno,
                            carteirinha_aluno, gerar_carteirinhas_turma_pdf,
                            chamadas_qrcode, registrar_presenca_api
)


app_name = "autentica"

urlpatterns = [
    path('login/', include('django.contrib.auth.urls'), name='login'),
    #path('logout/', views.logout, name='logout'),
    path('register/', register, name='register'),
    path('recover-password/', include('django.contrib.auth.urls'), name='password_reset'),

    #cadastro de aluno
    path('alunos/listar/', listar_alunos, name='listar_alunos'),
    path('alunos/cadastrar/', cadastrar_aluno, name='cadastrar_aluno'),
    path('alunos/<int:aluno_id>/editar/', editar_aluno, name='editar_aluno'),
    path('alunos/<int:aluno_id>/excluir/', excluir_aluno, name='excluir_aluno'),
    path('alunos/<int:aluno_id>/carteirinha/', carteirinha_aluno, name='carteirinha_aluno'),
    path('turmas/<path:turma_nome>/carteirinhas/pdf/', gerar_carteirinhas_turma_pdf, name='pdf_carteirinhas_turma'),
    path('chamada/qrcode/', chamadas_qrcode, name='chamada_qrcode'),
    path('api/registrar-presenca/', registrar_presenca_api, name='registrar_presenca_api'),
]
