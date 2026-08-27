from django.urls import path
from . import views

from django.urls import path
from . import views

urlpatterns = [

    path("", views.home, name="home"),
    path("Books/", views.books, name="books"),
    path("Books/create/", views.create_book, name="create_book"),
    path("Books/update/<int:id>/", views.update_book, name="update_book"),
    path("Books/delete/<int:id>/", views.delete_book, name="delete_book"),
    path("members/member/", views.members, name="members"),
    path("members/create/", views.create_member, name="create_member"),
    path("Loans/", views.loans, name="loans"),
    path("Loans/create/", views.create_loan, name="create_loan"),
    path("Loans/update/<int:id>/", views.update_loan, name="update_loan"),
    path("Loans/delete/<int:id>/", views.delete_loan, name="delete_loan"),
    path("Late Fees/", views.late_fees, name="late_fees"),
    path("books-list/", views.book_list, name="book_list"),
    path("export/", views.export_data, name="export_data"),
    path("import/", views.import_data, name="import_data"),
    path("<path:subpath>/", views.base, name="library"),
]

