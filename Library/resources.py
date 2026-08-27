from import_export import fields, resources
from import_export.widgets import ForeignKeyWidget

from .models import Book, Category, Loan, Member

class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category

class CategoryNameWidget(ForeignKeyWidget):
    """Resolve category names and create categories missing from an import."""

    def clean(self, value, row=None, **kwargs):
        name = str(value or "").strip()
        if not name:
            return None
        category, _ = Category.objects.get_or_create(name=name)
        return category


class BookResource(resources.ModelResource):
    category = fields.Field(
        attribute="category",
        column_name="category",
        widget=CategoryNameWidget(Category, "name"),
    )

    class Meta:
        model = Book
        import_id_fields = ("isbn",)


class MemberResource(resources.ModelResource):
    class Meta:
        model = Member


class LoanResource(resources.ModelResource):
    class Meta:
        model = Loan
