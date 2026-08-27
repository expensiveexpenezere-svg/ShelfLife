from django.db.models import Q, Sum
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Loan
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from .forms import BookForm, MemberForm
from .models import Book, Category, Member
from .forms import LoanForm


@login_required(login_url="home")
def base(request, subpath=None):
    return render(request, "Library/base.html", {"subpath": subpath})


def home(request):
    return render(request, "Library/home.html")


@login_required(login_url="home")
def books(request):
    books = Book.objects.select_related('category').all()

    search = request.GET.get('search')
    category = request.GET.get('category')

    if search:
        books = books.filter(
            Q(title__icontains=search) |
            Q(author__icontains=search) |
            Q(isbn__icontains=search)
        )

    if category:
        books = books.filter(category_id=category)

    categories = Category.objects.all().order_by('name')

    inventory_totals = books.aggregate(
        total_copies=Sum("quantity"),
        available_copies=Sum("available"),
    )
    context = {
        'books': books,
        'categories': categories,
        'book_count': books.count(),
        'total_copies': inventory_totals['total_copies'] or 0,
        'available_copies': inventory_totals['available_copies'] or 0,
    }
    return render(request, "Library/books.html", context)



@login_required(login_url="home")
def members(request):
    q = request.GET.get("q", "")

    members = Member.objects.all()

    if q:
        members = members.filter(
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(membership_id__icontains=q) |
            Q(email__icontains=q) |
            Q(phone__icontains=q)
        )

    return render(request, "Library/members.html", {
        "members": members,
        "q": q,
    })

@login_required(login_url="home")
def create_member(request):
    if request.method == "POST":
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("members")
    else:
        form = MemberForm()

    return render(request, "Library/create_member.html", {"form": form})


@login_required(login_url="home")
def loans(request):
    from .models import Loan
    loans = Loan.objects.all()
    
    search = request.GET.get('search')
    
    if search:
        loans = loans.filter(
            Q(book__title__icontains=search) |
            Q(member__first_name__icontains=search) |
            Q(member__last_name__icontains=search) |
            Q(status__icontains=search)
        )
    context = {
            'loans': loans,
            # 'search': search
        }   
    return render(request, "Library/loans.html", context)


@login_required(login_url="home")
def late_fees(request):
    report_generated_at = timezone.localtime()
    loans = Loan.objects.select_related("book", "member").filter(
        due_date__lte=report_generated_at.date(),
        status__in=["requested", "approved", "overdue"],
    )
    search = request.GET.get("search", "").strip()
    if search:
        loans = loans.filter(
            Q(book__title__icontains=search)
            | Q(book__isbn__icontains=search)
            | Q(member__first_name__icontains=search)
            | Q(member__last_name__icontains=search)
            | Q(member__membership_id__icontains=search)
        )

    loans = [loan for loan in loans.order_by("due_date", "due_time", "member__last_name") if loan.is_overdue()]
    total_fees = sum(loan.late_fee() for loan in loans)
    return render(request, "Library/late_fees.html", {
        "loans": loans,
        "search": search,
        "report_generated_at": report_generated_at,
        "total_fees": total_fees,
    })

@login_required(login_url="home")
def book_list(request):
    from .models import Book
    books = Book.objects.all()
    return render(request, "Library/book_list.html", {"books": books})

@login_required(login_url="home")
def create_book(request):
    if request.method == "POST":
        form = BookForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("book_list")

    else:
        form = BookForm()

    return render(request, "Library/create_book.html", {"form": form})

@login_required(login_url="home")
def delete_book(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == "POST":
        book.delete()
        return redirect("books")
    return render(request, "Library/delete_book.html", {"book": book})

@login_required(login_url="home")
def update_book(request, id):

    book = Book.objects.get(id=id)

    if request.method == "POST":
        form = BookForm(request.POST, instance=book)

        if form.is_valid():
            form.save()
            return redirect("books")

    else:
        form = BookForm(instance=book)

    return render(request, "Library/update_book.html", {"form": form})

@login_required(login_url="home")
def create_loan(request):
    if request.method == "POST":
        form = LoanForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("loans")

    else:
        form = LoanForm()

    return render(request, "Library/create_loan.html", {"form": form})


@login_required(login_url="home")
def update_loan(request, id):
    loan = get_object_or_404(Loan, id=id)
    if request.method == "POST":
        form = LoanForm(request.POST, instance=loan)
        if form.is_valid():
            form.save()
            return redirect("loans")
    else:
        form = LoanForm(instance=loan)

    return render(request, "Library/update_loan.html", {"form": form, "loan": loan})
from django.shortcuts import render

@login_required(login_url="home")
def delete_loan(request, id):
    loan = get_object_or_404(Loan, id=id)

    if request.method == "POST":
        loan.delete()
        return redirect("loans")

    return render(request, "Library/delete_loan.html", {"loan": loan})

@login_required(login_url="home")
def export_data(request):
    return render(request, "Library/export.html")

@login_required(login_url="home")
def import_data(request):
    return render(request, "Library/import.html")
