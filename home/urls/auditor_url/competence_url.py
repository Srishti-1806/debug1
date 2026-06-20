from django.urls import path
from home.views.auditor_views import competence_view

urlpatterns = [
    path('', competence_view.manage_competence, name='manage_competence'),
    path('update/<int:pk>/', competence_view.update_competence, name='update_competence'),
    path('delete/<int:pk>/', competence_view.delete_competence, name='delete_competence'),
]