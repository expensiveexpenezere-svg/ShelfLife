from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from Library.resources import BookResource, CategoryResource, LoanResource, MemberResource

from .models import Book, Member, Loan, Category


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    resource_classes = [CategoryResource]
    list_display = ('name', 'description')

@admin.register(Book)
class BookAdmin(ImportExportModelAdmin):
    resource_classes = [BookResource]
    list_display = (
        'title',
        'author',
        'category',
        'quantity',
        'available'
    )


@admin.register(Member)
class MemberAdmin(ImportExportModelAdmin):
    resource_classes = [MemberResource]
    list_display = (
        'first_name',
        'last_name',
        'email',
        'membership_id',
        'date_joined',
        'phone'
    )


@admin.register(Loan)
class LoanAdmin(ImportExportModelAdmin):
    resource_classes = [LoanResource]
    list_display = (
        'book',
        'member',
        'request_date',
        'borrow_date',
        'due_date',
        'due_time',
        'return_date',
        'status'
    )
