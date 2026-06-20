from django.urls import path

from home.views.market_views.b021_view import b021_add, b021_delete, b021_list, b021_view


urlpatterns = [
    path("b021/", b021_list, name="b021_list"),
    path("b021/add/", b021_add, name="b021_add"),
    path("b021/<int:record_id>/view/", b021_view, name="b021_view"),
    path("b021/<int:record_id>/edit/", b021_add, name="b021_edit"),
    path("b021/<int:record_id>/delete/", b021_delete, name="b021_delete"),
]
