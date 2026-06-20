from django.urls import path

from home.views.market_views.b014_view import (
    b014_add,
    b014_edit,
    b014_list,
    b014_haccp_add,
    b014_haccp_edit,
    b014_haccp_list,
    b014_iso22000_add,
    b014_iso22000_edit,
    b014_iso22000_list,
    b014_mdqms_add,
    b014_mdqms_edit,
    b014_mdqms_list,
)


urlpatterns = [
    path("b014/checklist/", b014_list, name="b014_list"),
    path("b014/add/", b014_add, name="b014_add"),
    path("b014/<int:checklist_id>/edit/", b014_edit, name="b014_edit"),
    path("b014/mdqms/checklist/", b014_mdqms_list, name="b014_mdqms_list"),
    path("b014/mdqms/add/", b014_mdqms_add, name="b014_mdqms_add"),
    path("b014/mdqms/<int:checklist_id>/edit/", b014_mdqms_edit, name="b014_mdqms_edit"),
    path("b014/iso-22000/checklist/", b014_iso22000_list, name="b014_iso22000_list"),
    path("b014/iso-22000/add/", b014_iso22000_add, name="b014_iso22000_add"),
    path("b014/iso-22000/<int:checklist_id>/edit/", b014_iso22000_edit, name="b014_iso22000_edit"),
    path("b014/haccp/checklist/", b014_haccp_list, name="b014_haccp_list"),
    path("b014/haccp/add/", b014_haccp_add, name="b014_haccp_add"),
    path("b014/haccp/<int:checklist_id>/edit/", b014_haccp_edit, name="b014_haccp_edit"),
]
